"""Validate and summarize a completed three-protocol Stage 5 result bundle."""
import argparse
import json
from pathlib import Path
import sys

import pandas as pd

# Allow running this file directly from the repository without installing it.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.pipeline.train_stage5 import EXPERIMENTS


PROVENANCE_KEYS = (
    'data_hashes', 'embedding_metadata_sha256', 'complete_article_ids_sha256',
    'split_summary', 'seq_len', 'pred_len', 'target_transform',
    'forecast_protocol', 'metric_policy',
)
SCENARIOS = ('full', 'missing_image', 'missing_text',
             'missing_image_text', 'partial_history')


def summarize(root, output_dir=None):
    root = Path(root)
    output = Path(output_dir) if output_dir else root/'summary'
    output.mkdir(parents=True, exist_ok=True)
    expected_seeds = {42, 43, 44}
    source_configs = {}
    result_frames, robustness_frames = [], []
    reference = None
    for name, (strategy, dropout) in EXPERIMENTS.items():
        folders = [p for p in (root/name).iterdir() if p.is_dir() and (p/'run_config.json').is_file()]
        if len(folders) != 1:
            raise ValueError(f'{name}: expected one completed run, found {folders}')
        folder = folders[0]
        config = json.loads((folder/'run_config.json').read_text(encoding='utf-8'))
        if config.get('status') != 'complete' or config.get('stage') != 5:
            raise ValueError(f'{name}: run must be complete Stage 5')
        if set(config['seeds']) != expected_seeds or config['models'] != ['fusion_full']:
            raise ValueError(f'{name}: wrong seed/model set')
        if config.get('missing_strategy') != strategy or config.get('train_dropout') != dropout:
            raise ValueError(f'{name}: training protocol differs from the plan')
        provenance = {key: config[key] for key in PROVENANCE_KEYS}
        if reference is None:
            reference = provenance
        elif provenance != reference:
            raise ValueError(f'{name}: input or evaluation provenance differs')
        results = pd.read_csv(folder/'model_results.csv')
        robustness = pd.read_csv(folder/'robustness_comparison.csv')
        if set(results.seed) != expected_seeds or len(results) != 3:
            raise ValueError(f'{name}: incomplete model_results.csv')
        if set(robustness.seed) != expected_seeds or len(robustness) != 15:
            raise ValueError(f'{name}: incomplete robustness_comparison.csv')
        if set(robustness.scenario) != set(SCENARIOS) or set(robustness['split']) != {'test'}:
            raise ValueError(f'{name}: incorrect test scenarios')
        if robustness.groupby('seed').scenario.nunique().ne(5).any():
            raise ValueError(f'{name}: missing or duplicate scenario per seed')
        results['experiment'] = name
        robustness['experiment'] = name
        result_frames.append(results)
        robustness_frames.append(robustness)
        source_configs[name] = {'run_id': config['run_id'], 'path': str(folder),
                                'source_hashes': config['source_hashes']}
    results = pd.concat(result_frames, ignore_index=True)
    robustness = pd.concat(robustness_frames, ignore_index=True)
    metrics = ['MAE', 'RMSE', 'wMAPE (%)']
    full_summary = results.groupby('experiment')[metrics].agg(['mean', 'std', 'count'])
    full_summary.columns = ['_'.join(col) for col in full_summary.columns]
    full_summary.reset_index().to_csv(output/'full_input_summary.csv', index=False)
    robustness.to_csv(output/'robustness_seed_results.csv', index=False)
    grouped = robustness.groupby(['experiment', 'scenario'])[
        metrics + ['MAE_degradation_pct']].agg(['mean', 'std', 'count'])
    grouped.columns = ['_'.join(col) for col in grouped.columns]
    grouped.reset_index().to_csv(output/'robustness_summary.csv', index=False)
    baseline = robustness[robustness.experiment.eq('full_training')][
        ['seed', 'scenario', 'MAE']].rename(columns={'MAE': 'baseline_MAE'})
    paired = robustness.merge(baseline, on=['seed', 'scenario'], validate='many_to_one')
    paired['MAE_change_vs_full_training_pct'] = 100 * (paired.MAE / paired.baseline_MAE - 1)
    paired.to_csv(output/'paired_vs_baseline.csv', index=False)
    (output/'provenance.json').write_text(json.dumps({
        'status': 'complete', 'protocol': 'retrained_with_modality_dropout',
        'reference': reference, 'experiments': source_configs,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('full_run_directory', help='Directory with three experiment subfolders')
    parser.add_argument('--output-dir')
    args = parser.parse_args()
    print(summarize(args.full_run_directory, args.output_dir))
