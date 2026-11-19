"""Do image/text embeddings add information beyond history and metadata? (cold-start, validation only)

All methods are fitted on the same restricted training set (training articles in the embedding
sample) and scored on the validation cohort. PCA and encoders are fitted on training articles only.
A shuffle control assigns embeddings to the wrong articles; it should remove any gain.
The test cohort is never read.
"""
import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import file_sha256, write_json
from src.data.cold_start import ColdStartConfig
from src.features.verify_embeddings import load_embedding_bundle
from src.pipeline.run_cold_start_baselines import prepare_cold_start, predict_simple, score

PCA_COMPONENTS = 16
KNN_NEIGHBOURS = 20
SHUFFLE_SEEDS = (42, 43, 44)
COMPARISONS = (('hm_image', 'hm'), ('hm_text', 'hm'), ('hm_both', 'hm'), ('m_both', 'm'),
               ('knn_both', 'group_age_median'),
               *(('hm_both', f'hm_both_shuffled_s{s}') for s in SHUFFLE_SEEDS),
               *(('m_both', f'm_both_shuffled_s{s}') for s in SHUFFLE_SEEDS))
AGE_GROUPS = (('all', None), ('1', (1,)), ('2', (2,)), ('3+', (3, 4, 6, 8, 12)))


def embedding_arrays(selected_csv, embeddings_dir):
    embeddings_dir = Path(embeddings_dir)
    image, text, availability, _ = load_embedding_bundle(
        selected_csv, embeddings_dir / 'image/image_embeddings.pt', embeddings_dir / 'text/text_embeddings.pt',
        embeddings_dir / 'metadata.json', require_full=False)
    ids = sorted(image)
    matrices = {'image': np.stack([image[k].numpy() for k in ids]).astype(np.float32),
                'text': np.stack([text[k].numpy() for k in ids]).astype(np.float32)}
    available = availability.reindex(ids)
    return ids, matrices, {'image': available.image_available.to_numpy(bool), 'text': available.text_available.to_numpy(bool)}


def pca_features(matrix, available, fit_mask, seed):
    from sklearn.decomposition import PCA
    model = PCA(n_components=PCA_COMPONENTS, random_state=seed).fit(matrix[fit_mask & available])
    out = model.transform(matrix).astype(np.float32)
    out[~available] = 0.0  # zero placeholder, as in production imputation
    return out, float(model.explained_variance_ratio_.sum())


def shuffle_within_splits(values, split_of_article, seed):
    """Give each article another article's embedding from the same split (a cyclic derangement)."""
    rng = np.random.default_rng(seed)
    shuffled = values.copy()
    for split in np.unique(split_of_article):
        order = rng.permutation(np.flatnonzero(split_of_article == split))
        if len(order) > 1:
            shuffled[order] = values[np.roll(order, -1)]
    return shuffled


def knn_prior(train_embedding, train_target, eval_embedding, fallback, k=KNN_NEIGHBOURS, chunk=1500):
    """Median target of the k most similar training articles (cosine; embeddings are L2-normalised)."""
    k = min(k, len(train_embedding))
    prediction = np.empty((len(eval_embedding), train_target.shape[1]))
    for start in range(0, len(eval_embedding), chunk):
        block = eval_embedding[start:start + chunk]
        sims = block @ train_embedding.T
        index = np.argpartition(-sims, k - 1, axis=1)[:, :k]
        prediction[start:start + chunk] = np.median(train_target[index], axis=1)
    zero = ~np.any(eval_embedding != 0, axis=1)
    prediction[zero] = fallback
    return prediction


def fit_predict(train_x, train_y, eval_x, categorical, seed):
    from sklearn.ensemble import HistGradientBoostingRegressor
    columns = []
    for h in range(train_y.shape[1]):
        model = HistGradientBoostingRegressor(
            max_iter=200, learning_rate=0.06, max_leaf_nodes=31, l2_regularization=1.0,
            categorical_features=categorical, early_stopping=False, random_state=seed)
        model.fit(train_x, np.log1p(train_y[:, h]))
        columns.append(np.clip(np.expm1(model.predict(eval_x)), 0, None))
    return np.column_stack(columns)


def paired_bootstrap(loss_a, loss_b, article_index, mask, repetitions=400, seed=2026):
    """Mean(loss_a - loss_b) over samples with articles resampled; negative: a is better."""
    diff = (loss_a - loss_b)[mask]
    articles, inverse = np.unique(article_index[mask], return_inverse=True)
    sums = np.bincount(inverse, weights=diff, minlength=len(articles))
    counts = np.bincount(inverse, minlength=len(articles)).astype(float)
    rng = np.random.default_rng(seed)
    weights = rng.multinomial(len(articles), np.full(len(articles), 1 / len(articles)), size=repetitions)
    draws = (weights @ sums) / (weights @ counts)
    return {'mean_difference': float(sums.sum() / counts.sum()), 'CI95_low': float(np.quantile(draws, .025)),
            'CI95_high': float(np.quantile(draws, .975)), 'n_articles': int(len(articles)), 'n_samples': int(mask.sum())}


def run_cold_start_embedding_baselines(weekly_dir, articles_csv, selected_csv, embeddings_dir, output_dir, config=None):
    config = config or ColdStartConfig()
    started = time.time()
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    data = prepare_cold_start(weekly_dir, articles_csv, config)
    ids, matrices, available = embedding_arrays(selected_csv, embeddings_dir)
    position = {key: i for i, key in enumerate(ids)}
    meta = data.meta
    art = meta.article_id.map(position)
    keep = (art.notna() & meta.split.isin(['train', 'val'])).to_numpy()
    meta = meta[keep].reset_index(drop=True)
    art = art[keep].to_numpy(dtype=int)
    history, observed, target = data.history[keep], data.observed[keep], data.target[keep]
    features, codes = data.features[keep], data.codes[keep]
    split_of = meta.split.to_numpy()
    train, val = split_of == 'train', split_of == 'val'

    selected = pd.read_csv(selected_csv, dtype={'article_id': str}).set_index('article_id').reindex(ids)
    split_of_article = selected.split.to_numpy()
    fit_mask = split_of_article == 'train'
    pca, explained = {}, {}
    for name in ('image', 'text'):
        pca[name], explained[name] = pca_features(matrices[name], available[name], fit_mask, config.seed)

    n_cat = codes.shape[1]
    static = features[:, [0, 7, 8]]
    cat = [False] * 3 + [True] * n_cat

    def per_sample(emb):
        return emb[art]

    base_hm = np.column_stack([features, codes])
    base_m = np.column_stack([static, codes])
    cat_hm = [False] * features.shape[1] + [True] * n_cat
    specs = {
        'h': (features, None),
        'hm': (base_hm, cat_hm),
        'm': (base_m, cat),
        'hm_image': (np.column_stack([base_hm, per_sample(pca['image'])]), cat_hm + [False] * PCA_COMPONENTS),
        'hm_text': (np.column_stack([base_hm, per_sample(pca['text'])]), cat_hm + [False] * PCA_COMPONENTS),
        'hm_both': (np.column_stack([base_hm, per_sample(pca['image']), per_sample(pca['text'])]),
                    cat_hm + [False] * 2 * PCA_COMPONENTS),
        'm_both': (np.column_stack([base_m, per_sample(pca['image']), per_sample(pca['text'])]),
                   cat + [False] * 2 * PCA_COMPONENTS)}
    for seed in SHUFFLE_SEEDS:
        both = np.column_stack([shuffle_within_splits(pca['image'], split_of_article, seed),
                                shuffle_within_splits(pca['text'], split_of_article, seed + 1000)])[art]
        specs[f'hm_both_shuffled_s{seed}'] = (np.column_stack([base_hm, both]), cat_hm + [False] * 2 * PCA_COMPONENTS)
        specs[f'm_both_shuffled_s{seed}'] = (np.column_stack([base_m, both]), cat + [False] * 2 * PCA_COMPONENTS)

    predictions, rows = {}, []
    for name, (x, categorical) in specs.items():
        predictions[name] = fit_predict(x[train], target[train], x[val], categorical, config.seed)
        print(f'{name} done ({time.time() - started:.0f}s)', flush=True)

    train_parts = (history[train], observed[train], meta[train], target[train], codes[train])
    val_parts = (history[val], observed[val], meta[val], target[val], codes[val])
    predictions['group_age_median'] = predict_simple('group_age_median', train_parts, val_parts, config.horizon)
    predictions['last_value'] = predict_simple('last_value', train_parts, val_parts, config.horizon)

    ages = meta.age.to_numpy()
    for kind in ('image', 'text', 'both'):
        pred = np.zeros_like(target[val], dtype=float)
        for age in np.unique(ages[val]):
            t, e = train & (ages == age), val & (ages == age)
            emb = {'image': matrices['image'], 'text': matrices['text'],
                   'both': np.concatenate([matrices['image'], matrices['text']], axis=1) / np.sqrt(2)}[kind]
            fallback = np.median(target[t], axis=0)
            pred[(ages[val] == age)] = knn_prior(emb[art[t]], target[t], emb[art[e]], fallback)
        predictions[f'knn_{kind}'] = pred

    for name, pred in predictions.items():
        rows.extend(score(name, 'val', meta[val], target[val], pred))
    pd.DataFrame(rows).to_csv(output / 'embedding_baseline_results.csv', index=False)

    loss = {name: np.abs(np.log1p(pred) - np.log1p(target[val])).mean(axis=1) for name, pred in predictions.items()}
    val_art, val_ages = art[val], ages[val]
    paired = []
    for a, b in COMPARISONS:
        for label, group in AGE_GROUPS:
            mask = np.ones(val.sum(), dtype=bool) if group is None else np.isin(val_ages, group)
            paired.append({'comparison': f'{a} - {b}', 'age_group': label,
                           **paired_bootstrap(loss[a], loss[b], val_art, mask)})
    pd.DataFrame(paired).to_csv(output / 'embedding_paired_differences.csv', index=False)

    floor = {}
    for base in ('hm', 'm'):
        shuffled = [float(loss[f'{base}_both_shuffled_s{s}'].mean()) for s in SHUFFLE_SEEDS]
        floor[base] = {'real_embeddings': float(loss[f'{base}_both'].mean()), 'without_embeddings': float(loss[base].mean()),
                       'shuffled_mean': float(np.mean(shuffled)), 'shuffled_min': min(shuffled), 'shuffled_max': max(shuffled)}
    group_of = selected.product_group_name.to_numpy()
    sanity = {}
    for name in ('image', 'text'):
        ok = available[name]
        a, b = np.flatnonzero((split_of_article == 'val') & ok), np.flatnonzero((split_of_article == 'train') & ok)
        nearest = b[(matrices[name][a] @ matrices[name][b].T).argmax(axis=1)]
        sanity[f'{name}_top1_same_product_group'] = float((group_of[a] == group_of[nearest]).mean())
    write_json(output / 'run_config.json', {
        'status': 'complete', 'stage': 'cold_start_embedding_baselines', 'evaluated_splits': ['val'],
        'test_evaluated': False, 'pca_components': PCA_COMPONENTS, 'pca_explained_variance': explained,
        'knn_neighbours': KNN_NEIGHBOURS, 'MAE_log1p_with_shuffled_embeddings': floor, 'train_articles': int((split_of_article == 'train').sum()),
        'val_articles': int((split_of_article == 'val').sum()), 'train_samples': int(train.sum()),
        'val_samples': int(val.sum()), 'embedding_sanity': sanity,
        'selected_articles_sha256': file_sha256(selected_csv), 'elapsed_seconds': time.time() - started,
        'note': 'same restricted training set for every method; GBM is deterministic without subsampling; '
                'shuffle control uses seeds 42-44; bootstrap resamples validation articles only and ignores training '
                'variability, so judge gains against the shuffled-embedding spread'})
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--weekly-dir', default='processed_data/v2')
    parser.add_argument('--articles-csv', default='raw_data/articles.csv')
    parser.add_argument('--selected-csv', required=True)
    parser.add_argument('--embeddings-dir', required=True)
    parser.add_argument('--output-dir', required=True)
    args = parser.parse_args()
    print(run_cold_start_embedding_baselines(args.weekly_dir, args.articles_csv, args.selected_csv,
                                             args.embeddings_dir, args.output_dir))


if __name__ == '__main__':
    main()
