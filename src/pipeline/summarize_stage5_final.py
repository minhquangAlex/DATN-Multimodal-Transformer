"""Paired, article-clustered comparisons for the fixed Stage 5 test cohort."""
from pathlib import Path
import json

import numpy as np
import pandas as pd

from src.config import write_json


EXPERIMENTS = ('full_training', 'dropout_zero', 'dropout_learned', 'dropout_zero_p03')
SCENARIOS = ('full', 'missing_image', 'missing_text', 'missing_image_text',
             'partial_history', 'partial_history_3', 'partial_history_9')


def _article_errors(path):
    frame = pd.read_csv(path, dtype={'article_id': str})
    required = {'article_id', 'forecast_origin', 'horizon', 'actual', 'prediction'}
    if not required.issubset(frame):
        raise ValueError(f'Prediction columns missing: {path}')
    if frame.duplicated(['article_id', 'forecast_origin', 'horizon']).any():
        raise ValueError(f'Duplicate prediction keys: {path}')
    frame['absolute_error'] = (frame.actual - frame.prediction).abs()
    return frame


def _paired_difference(left, right, bootstrap_seed, repetitions):
    keys = ['article_id', 'forecast_origin', 'horizon']
    paired = left.merge(right, on=keys, suffixes=('_left', '_right'),
                        validate='one_to_one')
    if len(paired) != len(left) or len(paired) != len(right):
        raise ValueError('Paired models do not cover identical test samples')
    if not np.allclose(paired.actual_left, paired.actual_right, rtol=0, atol=0):
        raise ValueError('Paired models have different targets')
    errors = paired.groupby('article_id')[['absolute_error_left',
                                            'absolute_error_right']].mean()
    delta = (errors.absolute_error_left - errors.absolute_error_right).to_numpy()
    rng = np.random.default_rng(bootstrap_seed)
    samples = np.empty(repetitions)
    for index in range(repetitions):
        samples[index] = delta[rng.integers(0, len(delta), len(delta))].mean()
    return {'n_articles': len(delta), 'n_predictions': len(paired),
            'MAE_difference': float(delta.mean()),
            'CI95_low': float(np.quantile(samples, .025)),
            'CI95_high': float(np.quantile(samples, .975))}


def summarize_stage5_final(reanalysis_dir, output_dir, *, seeds=(42, 43, 44),
                           repetitions=1000, bootstrap_seed=2026):
    """Compare each selected model against full training on identical test rows.

    The bootstrap resamples products, keeping their rolling origins and horizons
    together. It describes uncertainty over products, not independent training runs.
    Seed variation is reported separately.
    """
    if repetitions < 100:
        raise ValueError('Use at least 100 bootstrap repetitions')
    source, output = Path(reanalysis_dir), Path(output_dir)
    config = json.loads((source/'run_config.json').read_text(encoding='utf-8'))
    if config.get('status') != 'complete' or set(EXPERIMENTS) - set(config.get('source_runs', {})):
        raise ValueError('Require completed four-model Stage 5 reanalysis')
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    for scenario in SCENARIOS:
        for seed in seeds:
            baseline = _article_errors(source/'predictions/full_training'/
                                       f'seed{seed}_{scenario}.csv.gz')
            for experiment in EXPERIMENTS[1:]:
                selected = _article_errors(source/'predictions'/experiment/
                                           f'seed{seed}_{scenario}.csv.gz')
                comparison = _paired_difference(selected, baseline,
                    bootstrap_seed + seed, repetitions)
                rows.append({'scenario': scenario, 'seed': seed,
                             'experiment': experiment, 'reference': 'full_training',
                             **comparison})
    frame = pd.DataFrame(rows)
    frame.to_csv(output/'paired_article_bootstrap.csv', index=False)
    summary = frame.groupby(['experiment', 'scenario']).agg(
        MAE_difference_mean=('MAE_difference', 'mean'),
        MAE_difference_sd=('MAE_difference', 'std'),
        seeds=('seed', 'nunique')).reset_index()
    summary.to_csv(output/'paired_seed_summary.csv', index=False)
    write_json(output/'run_config.json', {
        'status': 'complete', 'protocol': 'paired_article_cluster_bootstrap',
        'reference_run_config': str(source/'run_config.json'),
        'cohort_sha256': config['complete_article_ids_sha256'],
        'mask_order_sha256': config['mask_order_sha256'],
        'seeds': list(seeds), 'bootstrap_seed': bootstrap_seed,
        'bootstrap_repetitions': repetitions,
        'interpretation': 'CI resamples articles; seed standard deviation is separate',
    })
    return output
