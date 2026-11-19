"""Seed-pooled summaries and paired comparisons for the cold-start Transformers (validation only)."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import write_json
from src.pipeline.run_cold_start_embedding_baselines import paired_bootstrap

AGE_GROUPS = (('all', None), ('1', (1,)), ('2', (2,)), ('3+', (3, 4, 6, 8, 12)))
# (variant A, variant B, scenario): A - B on MAE_log1p; negative means A is better.
COMPARISONS = (
    ('sales_meta', 'sales_only', 'full'),
    ('sales_meta_img_txt', 'sales_meta', 'full'),
    ('sales_img_txt', 'sales_only', 'full'),
    ('sales_meta_img_txt_dropout', 'sales_meta', 'full'),
    ('sales_meta_img_txt_dropout', 'sales_meta_img_txt', 'full'),
    ('sales_meta_img_txt', 'sales_only', 'no_static'),
    ('sales_meta_img_txt_dropout', 'sales_only', 'no_static'),
    ('sales_meta', 'sales_only', 'no_static'),
    ('sales_meta_dropout', 'sales_only', 'no_static'),
    ('sales_img_txt_dropout', 'sales_only', 'no_static'),
    ('sales_meta_img_txt_dropout', 'sales_meta_dropout', 'no_image_text'),
)
# Chosen after seeing the main results; reported separately as post hoc.
POST_HOC = (
    ('sales_meta_img_txt_dropout', 'sales_meta_dropout', 'no_meta'),
    ('sales_meta_img_txt_dropout', 'sales_only', 'no_meta'),
    ('sales_meta_img_txt_dropout', 'sales_img_txt_dropout', 'no_meta'),
    ('sales_img_txt_dropout', 'sales_only', 'full'),
    ('sales_img_txt', 'sales_meta', 'full'),
)


def _sample_loss(predictions_dir, variant, scenario, seeds, target):
    """Per-sample log-scale error averaged over horizons, and its mean over seeds."""
    losses = []
    for seed in seeds:
        arrays = np.load(Path(predictions_dir) / f'{variant}_seed{seed}.npz')
        key = scenario if scenario in arrays.files else 'full'  # scenario removes nothing this variant uses
        losses.append(np.abs(np.log1p(arrays[key]) - np.log1p(target)).mean(axis=1))
    return np.mean(losses, axis=0), np.array(losses)


def analyze_cold_start_transformer(results_dir, baseline_dir=None, comparisons=COMPARISONS, name='transformer_paired_differences',
                                 index_file='val_index.npz'):
    results_dir = Path(results_dir)
    results = pd.read_csv(results_dir / 'transformer_results.csv')
    index = np.load(results_dir / index_file)
    target, ages, article = index['target'], index['age'], index['article']
    overall = results[results.age == 'all']

    summary = overall.groupby(['variant', 'scenario']).agg(
        seeds=('seed', 'nunique'), MAE_log1p=('MAE_log1p', 'mean'), MAE_log1p_sd=('MAE_log1p', 'std'),
        MAE=('MAE', 'mean'), MAE_sd=('MAE', 'std'), RMSE=('RMSE', 'mean'), bias=('bias', 'mean'),
        best_epoch=('best_epoch', 'mean')).reset_index()
    summary.to_csv(results_dir / 'transformer_summary.csv', index=False)

    by_age = results[results.scenario == 'full'].groupby(['variant', 'age']).MAE_log1p.mean().unstack()
    by_age.to_csv(results_dir / 'transformer_by_age.csv')

    full = summary[summary.scenario == 'full'].set_index('variant').MAE_log1p
    degradation = summary.assign(change_vs_full=summary.apply(
        lambda r: r.MAE_log1p - full[r.variant], axis=1))
    degradation = degradation[degradation.scenario != 'full'][['variant', 'scenario', 'MAE_log1p', 'change_vs_full']]
    degradation.to_csv(results_dir / 'transformer_robustness.csv', index=False)

    seeds_by_variant = {v: sorted(overall[overall.variant == v].seed.unique()) for v in overall.variant.unique()}
    rows = []
    for a, b, scenario in comparisons:
        if a not in seeds_by_variant or b not in seeds_by_variant:
            continue
        seeds = sorted(set(seeds_by_variant[a]) & set(seeds_by_variant[b]))
        loss_a = _sample_loss(results_dir / 'predictions', a, scenario, seeds, target)
        loss_b = _sample_loss(results_dir / 'predictions', b, scenario, seeds, target)
        per_seed = (loss_a[1] - loss_b[1]).mean(axis=1)
        for label, group in AGE_GROUPS:
            mask = np.ones(len(target), dtype=bool) if group is None else np.isin(ages, group)
            rows.append({'A': a, 'B': b, 'scenario': scenario, 'age_group': label, 'seeds': len(seeds),
                         **paired_bootstrap(loss_a[0], loss_b[0], article, mask),
                         'seeds_where_A_better': int((per_seed < 0).sum()) if label == 'all' else None,
                         'per_seed_difference_sd': float(per_seed.std(ddof=1)) if label == 'all' and len(seeds) > 1 else None})
    paired = pd.DataFrame(rows)
    paired.to_csv(results_dir / f'{name}.csv', index=False)

    reference = None
    if baseline_dir:
        base = pd.read_csv(Path(baseline_dir) / 'embedding_baseline_results.csv')
        base = base[(base.horizon == 'all') & (base.age == 'all')].set_index('baseline')
        reference = {name: float(base.loc[name, 'MAE_log1p']) for name in ('last_value', 'h', 'm', 'hm', 'hm_both') if name in base.index}
        write_json(results_dir / 'gbm_reference.json', reference)
    return summary, paired, degradation, reference


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--results-dir', required=True)
    parser.add_argument('--baseline-dir')
    args = parser.parse_args()
    summary, paired, degradation, reference = analyze_cold_start_transformer(args.results_dir, args.baseline_dir)
    print(summary.round(4).to_string())
    print(paired[paired.age_group == 'all'].round(4).to_string())


if __name__ == '__main__':
    main()
