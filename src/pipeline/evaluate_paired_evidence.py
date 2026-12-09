"""Paired comparisons from saved Stage 4/5 test predictions.

These are exploratory comparisons on the already inspected 2020 test weeks.
The bootstrap resamples products and two-origin time blocks; seed variation is
reported separately. It does not create a new independent holdout.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import write_json


KEYS = ['article_id', 'forecast_origin', 'horizon']
SEEDS = (42, 43, 44)
SCENARIOS = ('full', 'missing_image', 'missing_text', 'missing_image_text',
             'partial_history')


def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def _predictions(path):
    path = Path(path)
    frame = pd.read_csv(path, usecols=[*KEYS, 'actual', 'prediction'],
                        dtype={'article_id': str, 'forecast_origin': str})
    if frame.empty or frame[KEYS].isna().any().any() or frame.duplicated(KEYS).any():
        raise ValueError(f'Prediction keys are empty, missing or duplicated: {path}')
    if not np.isfinite(frame[['actual', 'prediction']].to_numpy()).all():
        raise ValueError(f'Non-finite prediction values: {path}')
    if (frame[['actual', 'prediction']] < 0).any().any():
        raise ValueError(f'Negative sales or prediction: {path}')
    return frame.set_index(KEYS).sort_index()


def _resample_weights(article_count, origin_count, repetitions, seed, block_length=2):
    rng = np.random.default_rng(seed)
    products = np.empty((repetitions, article_count), dtype=np.float32)
    origins = np.empty((repetitions, origin_count), dtype=np.float32)
    for row in range(repetitions):
        products[row] = np.bincount(
            rng.integers(article_count, size=article_count), minlength=article_count)
        starts = rng.integers(origin_count,
                              size=int(np.ceil(origin_count / block_length)))
        sampled = np.concatenate([(start + np.arange(block_length)) % origin_count
                                  for start in starts])[:origin_count]
        origins[row] = np.bincount(sampled, minlength=origin_count)
    return products, origins


def _compare(left, right, *, repetitions, bootstrap_seed):
    if not left.index.equals(right.index):
        raise ValueError('Compared models do not have identical product/origin/horizon keys')
    if not np.allclose(left.actual.to_numpy(), right.actual.to_numpy(), rtol=0, atol=1e-7):
        raise ValueError('Compared models do not have identical targets')
    articles = left.index.get_level_values('article_id').unique()
    origins = left.index.get_level_values('forecast_origin').unique()
    horizons = left.index.get_level_values('horizon').unique()
    if len(left) != len(articles) * len(origins) * len(horizons):
        raise ValueError('Paired test panel is not a complete product/origin/horizon grid')
    left_error = np.abs(left.actual.to_numpy() - left.prediction.to_numpy())
    right_error = np.abs(right.actual.to_numpy() - right.prediction.to_numpy())
    delta = pd.Series(left_error - right_error, index=left.index)
    matrix = delta.groupby(level=['article_id', 'forecast_origin']).mean().unstack()
    matrix = matrix.reindex(index=articles, columns=origins)
    if matrix.isna().any().any():
        raise ValueError('Paired error panel is incomplete')
    product_weights, time_weights = _resample_weights(
        len(articles), len(origins), repetitions, bootstrap_seed)
    draws = ((product_weights @ matrix.to_numpy(dtype=np.float32)) * time_weights).sum(axis=1)
    draws /= len(articles) * len(origins)
    left_mae, right_mae = float(left_error.mean()), float(right_error.mean())
    return {
        'n_articles': len(articles), 'n_origins': len(origins),
        'n_predictions': len(left), 'left_MAE': left_mae, 'right_MAE': right_mae,
        'MAE_difference': left_mae - right_mae,
        'relative_difference_pct': 100 * (left_mae / right_mae - 1),
        'CI95_low': float(np.quantile(draws, .025)),
        'CI95_high': float(np.quantile(draws, .975)),
    }


def evaluate_paired_evidence(stage4_dir, stage5_reanalysis_dir, output_dir,
                             *, repetitions=400, bootstrap_seed=2026, verbose=False):
    """Compare all models on the existing test; positive difference is worse."""
    if repetitions < 200:
        raise ValueError('Use at least 200 bootstrap repetitions')
    stage4, stage5, output = map(Path, (stage4_dir, stage5_reanalysis_dir, output_dir))
    config4 = json.loads((stage4/'run_config.json').read_text(encoding='utf-8'))
    config5 = json.loads((stage5/'run_config.json').read_text(encoding='utf-8'))
    if (config4.get('status') != 'complete' or config5.get('status') != 'complete'
            or config4.get('data_hashes') != config5.get('data_hashes')
            or config4.get('embedding_metadata_sha256') != config5.get('embedding_metadata_sha256')
            or config4.get('complete_article_ids_sha256') != config5.get('complete_article_ids_sha256')
            or config4.get('seeds') != list(SEEDS)):
        raise ValueError('Stage 4 and 5 run provenance or seed lists differ')
    if set(('full_training', 'dropout_zero', 'dropout_zero_p03', 'dropout_learned')) - set(config5['source_runs']):
        raise ValueError('Stage 5 reanalysis does not include all compared checkpoints')

    files = {}
    rows = []

    def read(path):
        path = Path(path)
        if not path.is_file():
            raise FileNotFoundError(path)
        files[str(path.resolve())] = _sha256(path)
        return _predictions(path)

    def add(family, scenario, seed, left_name, right_name, left_path, right_path):
        left, right = read(left_path), read(right_path)
        statistics = _compare(left, right, repetitions=repetitions,
                              bootstrap_seed=bootstrap_seed + seed)
        rows.append({'family': family, 'scenario': scenario, 'seed': seed,
                     'left_model': left_name, 'right_model': right_name,
                     **statistics})
        if verbose:
            print(f'{family} {scenario} seed={seed}: {left_name} − {right_name} = '
                  f'{statistics["MAE_difference"]:.6f}', flush=True)

    for seed in SEEDS:
        sales = stage4/'predictions'/f'fusion_sales_seed{seed}.csv.gz'
        for model in ('fusion_sales_image', 'fusion_sales_text', 'fusion_full'):
            add('stage4_modalities', 'full', seed, model, 'fusion_sales',
                stage4/'predictions'/f'{model}_seed{seed}.csv.gz', sales)
        for scenario in SCENARIOS:
            source = lambda name: stage5/'predictions'/name/f'seed{seed}_{scenario}.csv.gz'
            add('dropout_effect', scenario, seed, 'dropout_zero', 'full_training',
                source('dropout_zero'), source('full_training'))
            add('dropout_probability', scenario, seed, 'dropout_zero_p03', 'dropout_zero',
                source('dropout_zero_p03'), source('dropout_zero'))
            add('mask_strategy', scenario, seed, 'dropout_learned', 'dropout_zero',
                source('dropout_learned'), source('dropout_zero'))
            if scenario != 'partial_history':
                for model in ('dropout_zero', 'dropout_zero_p03', 'dropout_learned'):
                    add('sales_only_reference', scenario, seed, model, 'fusion_sales',
                        source(model), sales)

    results = pd.DataFrame(rows)
    summary = results.groupby(['family', 'scenario', 'left_model', 'right_model'],
                              as_index=False).agg(
        MAE_difference_mean=('MAE_difference', 'mean'),
        MAE_difference_sd=('MAE_difference', 'std'),
        relative_difference_pct_mean=('relative_difference_pct', 'mean'),
        favorable_seeds=('MAE_difference', lambda values: int((values < 0).sum())),
        n_seeds=('seed', 'nunique'))
    if not summary.n_seeds.eq(3).all():
        raise ValueError('Every comparison must have all three seeds')
    output.mkdir(parents=True, exist_ok=True)
    results.to_csv(output/'paired_seed_results.csv', index=False)
    summary.to_csv(output/'paired_summary.csv', index=False)
    write_json(output/'run_config.json', {
        'status': 'complete', 'analysis': 'exploratory_paired_existing_test',
        'test_reused': True, 'source_stage4_run': config4['run_id'],
        'source_stage5_reanalysis': str(stage5),
        'data_hashes': config4['data_hashes'],
        'embedding_metadata_sha256': config4['embedding_metadata_sha256'],
        'cohort_sha256': config4['complete_article_ids_sha256'],
        'seeds': list(SEEDS), 'bootstrap_seed': bootstrap_seed,
        'bootstrap_repetitions': repetitions,
        'bootstrap_protocol': 'paired article resampling and circular two-origin time blocks; seed variation separate',
        'interpretation': 'CI is per seed and exploratory; no independent final test',
        'prediction_sha256': files,
    })
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage4-dir', required=True)
    parser.add_argument('--stage5-reanalysis-dir', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--repetitions', type=int, default=400)
    args = parser.parse_args()
    print(evaluate_paired_evidence(args.stage4_dir, args.stage5_reanalysis_dir,
                                   args.output_dir, repetitions=args.repetitions, verbose=True))
