"""Cold-start cohort and sales/metadata baselines (CPU only).

Development uses the validation cohort. The test cohort stays unread unless
``--evaluate-test`` is passed, so it can serve as a near-holdout after the
configuration is frozen. No image or text embeddings are used here.
"""
import argparse
import platform
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

from src.config import file_sha256, write_json
from src.data.cold_start import (ColdStartConfig, assert_no_future_information, build_samples,
                                 encode_metadata, launch_table, select_embedding_sample, weekly_matrix)

BASELINES = ('zero', 'last_value', 'observed_mean', 'age_ratio', 'group_age_median',
             'gbm_history', 'gbm_metadata', 'gbm_history_metadata')


def history_features(history, observed, meta, week_sin, week_cos):
    age = meta.age.to_numpy().astype(np.float32)
    first = history[np.arange(len(history)), observed.argmax(axis=1)]
    stats = np.column_stack([
        age, np.log1p(history[:, -1]), np.log1p(history.sum(axis=1) / age), np.log1p(history.max(axis=1)),
        np.log1p(history.sum(axis=1)), np.log1p(first), (observed & (history == 0)).sum(axis=1),
        week_sin[meta.origin_index.to_numpy()], week_cos[meta.origin_index.to_numpy()]])
    return stats.astype(np.float32)


def predict_simple(name, train, evaluation, horizon):
    """Closed-form baselines; fitted statistics come from training samples only."""
    history, observed, meta, target, codes = evaluation
    age = meta.age.to_numpy()
    mean_obs = history.sum(axis=1) / age
    if name == 'zero':
        return np.zeros((len(history), horizon))
    if name == 'last_value':
        return np.repeat(history[:, -1:], horizon, axis=1).astype(np.float64)
    if name == 'observed_mean':
        return np.repeat(mean_obs[:, None], horizon, axis=1)
    train_history, _, train_meta, train_target, train_codes = train
    train_age = train_meta.age.to_numpy()
    train_mean = train_history.sum(axis=1) / train_age
    pred = np.zeros((len(history), horizon))
    for a in np.unique(age):
        t, e = train_age == a, age == a
        for h in range(horizon):
            if name == 'age_ratio':
                ratio = np.median(train_target[t, h] / train_mean[t])
                pred[e, h] = mean_obs[e] * ratio
            elif name == 'group_age_median':
                base = np.median(train_target[t, h])
                frame = pd.DataFrame({'g': train_codes[t, 0], 'y': train_target[t, h]}).groupby('g').y.agg(['median', 'count'])
                median = frame['median'][frame['count'] >= 20]
                pred[e, h] = pd.Series(evaluation[4][e, 0]).map(median).fillna(base).to_numpy()
    return pred


def fit_predict_gbm(variant, train_x, train_y, eval_x, categorical, seed):
    from sklearn.ensemble import HistGradientBoostingRegressor
    columns = {'gbm_history': 'h', 'gbm_metadata': 'm', 'gbm_history_metadata': 'hm'}[variant]
    predictions = []
    for h in range(train_y.shape[1]):
        model = HistGradientBoostingRegressor(
            max_iter=200, learning_rate=0.06, max_leaf_nodes=31, l2_regularization=1.0,
            categorical_features=categorical[columns] or None, early_stopping=False, random_state=seed)
        model.fit(train_x[columns], np.log1p(train_y[:, h]))
        predictions.append(np.clip(np.expm1(model.predict(eval_x[columns])), 0, None))
    return np.column_stack(predictions)


def score(name, split, meta, target, pred):
    rows = []
    for age in [None] + sorted(meta.age.unique()):
        mask = np.ones(len(meta), dtype=bool) if age is None else (meta.age.to_numpy() == age)
        for h in [None] + list(range(target.shape[1])):
            y = target[mask] if h is None else target[mask][:, h]
            p = pred[mask] if h is None else pred[mask][:, h]
            error = p - y
            rows.append({'baseline': name, 'split': split, 'age': 'all' if age is None else int(age),
                         'horizon': 'all' if h is None else h + 1, 'n': int(y.size),
                         'MAE': float(np.abs(error).mean()), 'RMSE': float(np.sqrt((error ** 2).mean())),
                         'bias': float(error.mean()),
                         'MAE_log1p': float(np.abs(np.log1p(p) - np.log1p(y)).mean()),
                         'wMAPE (%)': float(100 * np.abs(error).sum() / y.sum()) if y.sum() > 0 else float('nan'),
                         'mean_actual': float(y.mean()), 'zero_fraction_actual': float((y == 0).mean())})
    return rows


TIERS = ((1, 2, '1'), (2, 5, '2-4'), (5, 20, '5-19'), (20, np.inf, '20+'))


def score_by_launch_volume(name, split, meta, history, observed, target, pred):
    """Post-hoc strata by launch-week demand, which is known at every origin."""
    first = history[np.arange(len(history)), observed.argmax(axis=1)]
    rows = []
    for low, high, label in TIERS:
        mask = (first >= low) & (first < high)
        if not mask.any():
            continue
        for age in [None] + sorted(meta.age.unique()):
            sel = mask if age is None else mask & (meta.age.to_numpy() == age)
            if not sel.any():
                continue
            error = pred[sel] - target[sel]
            rows.append({'baseline': name, 'split': split, 'launch_week_demand': label,
                         'age': 'all' if age is None else int(age), 'n': int(error.size),
                         'MAE': float(np.abs(error).mean()),
                         'MAE_log1p': float(np.abs(np.log1p(pred[sel]) - np.log1p(target[sel])).mean()),
                         'bias': float(error.mean()), 'mean_actual': float(target[sel].mean())})
    return rows


def prepare_cold_start(weekly_dir, articles_csv, config):
    """Cohort, samples and leak-free features shared by every cold-start experiment."""
    weekly_dir = Path(weekly_dir)
    weekly = pd.read_csv(weekly_dir / 'weekly_sales_all.csv', dtype={'article_id': str})
    calendar = pd.read_csv(weekly_dir / 'week_calendar.csv')
    articles = pd.read_csv(articles_csv, dtype={'article_id': str})
    ids, week_ids, labels, matrix = weekly_matrix(weekly, calendar, config)
    complete = calendar[calendar.is_complete_week.astype(bool)].sort_values('year_week')
    week_sin, week_cos = complete.week_sin.to_numpy(), complete.week_cos.to_numpy()
    launch = launch_table(ids, week_ids, labels, matrix, config)
    meta, history, observed, target = build_samples(matrix, launch, labels, config)
    assert_no_future_information(meta, history, observed, launch.set_index('article_id').launch_index)
    features = history_features(history, observed, meta, week_sin, week_cos)
    train_ids = launch.article_id[launch.split == 'train']
    codes = encode_metadata(articles, train_ids).reindex(meta.article_id).fillna(0).to_numpy(dtype=np.int64)
    return SimpleNamespace(articles=articles, launch=launch, labels=labels, matrix=matrix, meta=meta,
                           history=history, observed=observed, target=target, features=features, codes=codes)


def run_cold_start_baselines(weekly_dir, articles_csv, output_dir, evaluate_test=False, config=None):
    config = config or ColdStartConfig()
    started = time.time()
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    data = prepare_cold_start(weekly_dir, articles_csv, config)
    weekly_dir = Path(weekly_dir)
    articles, launch, labels, matrix = data.articles, data.launch, data.labels, data.matrix
    meta, history, observed, target = data.meta, data.history, data.observed, data.target
    features, codes = data.features, data.codes

    sets = {'h': features, 'm': np.column_stack([features[:, [0, 7, 8]], codes]),
            'hm': np.column_stack([features, codes])}
    n_cat = codes.shape[1]
    categorical = {'h': None, 'm': [False] * 3 + [True] * n_cat, 'hm': [False] * features.shape[1] + [True] * n_cat}

    split_of = meta.split.to_numpy()
    selection = {name: split_of == name for name in ('train', 'val', 'test')}
    evaluated = ['val'] + (['test'] if evaluate_test else [])
    train_parts = (history[selection['train']], observed[selection['train']], meta[selection['train']],
                   target[selection['train']], codes[selection['train']])
    train_x = {k: v[selection['train']] for k, v in sets.items()}
    rows, tier_rows = [], []
    for split in evaluated:
        m = selection[split]
        eval_parts = (history[m], observed[m], meta[m], target[m], codes[m])
        eval_x = {k: v[m] for k, v in sets.items()}
        for name in BASELINES:
            if name.startswith('gbm_'):
                pred = fit_predict_gbm(name, train_x, train_parts[3], eval_x, categorical, config.seed)
            else:
                pred = predict_simple(name, train_parts, eval_parts, config.horizon)
            rows.extend(score(name, split, meta[m], target[m], pred))
            tier_rows.extend(score_by_launch_volume(name, split, meta[m], eval_parts[0], eval_parts[1], target[m], pred))
            print(f'{split} {name} done ({time.time() - started:.0f}s)', flush=True)
    results = pd.DataFrame(rows)
    results.to_csv(output / 'baseline_results.csv', index=False)
    pd.DataFrame(tier_rows).to_csv(output / 'baseline_results_by_launch_volume.csv', index=False)

    sample = select_embedding_sample(launch, articles, config)
    cohort = launch.drop(columns=['row']).assign(
        product_group_name=launch.article_id.map(articles.set_index('article_id').product_group_name),
        in_embedding_sample=launch.article_id.isin(sample))
    cohort.to_csv(output / 'cold_start_articles.csv', index=False)

    totals = {}
    for split in ('train', 'val', 'test'):
        week_mask = labels == split
        total = float(matrix[:, week_mask].sum())
        members = launch.row[launch.split == split].to_numpy()
        totals[split] = {
            'launched_articles': int((launch.split == split).sum()),
            'samples': int(selection[split].sum()),
            'samples_per_age': {int(a): int(((split_of == split) & (meta.age.to_numpy() == a)).sum()) for a in config.ages},
            'share_of_split_period_demand_from_launched_articles': float(matrix[members][:, week_mask].sum() / total),
            'target_zero_fraction': float((target[selection[split]] == 0).mean()),
            'in_embedding_sample': int(cohort[cohort.split == split].in_embedding_sample.sum())}
    write_json(output / 'cold_start_summary.json', totals)
    write_json(output / 'run_config.json', {
        'status': 'complete', 'stage': 'cold_start_baselines', 'evaluated_splits': evaluated,
        'test_evaluated': bool(evaluate_test), 'baselines': list(BASELINES),
        'config': {k: (list(v) if isinstance(v, tuple) else v) for k, v in vars(config).items()},
        'inputs_sha256': {'weekly_sales_all.csv': file_sha256(weekly_dir / 'weekly_sales_all.csv'),
                          'week_calendar.csv': file_sha256(weekly_dir / 'week_calendar.csv'),
                          'articles.csv': file_sha256(articles_csv)},
        'python': platform.python_version(), 'elapsed_seconds': time.time() - started,
        'target_definition': 'observed transaction row count; not unconstrained latent demand',
        'protocol': 'launch-week cohorts; article-disjoint splits; origin = launch + age; '
                    'metadata encoders fitted on training articles only; no embeddings'})
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--weekly-dir', default='processed_data/v2')
    parser.add_argument('--articles-csv', default='raw_data/articles.csv')
    parser.add_argument('--output-dir', default='results/cold_start_v1')
    parser.add_argument('--evaluate-test', action='store_true',
                        help='Also score the untouched test cohort; use only after freezing the protocol.')
    args = parser.parse_args()
    print(run_cold_start_baselines(args.weekly_dir, args.articles_csv, args.output_dir, args.evaluate_test))


if __name__ == '__main__':
    main()
