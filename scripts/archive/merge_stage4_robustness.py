"""Combine completed per-seed Stage 4 evaluations after a Kaggle timeout."""
import argparse
import json
from pathlib import Path

import pandas as pd


SCENARIOS = {'full', 'missing_image', 'missing_text',
             'missing_image_text', 'partial_history'}
PROVENANCE_FIELDS = ('data_hashes', 'embedding_metadata_sha256',
                     'complete_article_ids_sha256', 'source_hashes',
                     'seq_len', 'pred_len', 'batch_size', 'learning_rate',
                     'target_transform', 'selection_policy',
                     'forecast_protocol', 'metric_policy')


def merge(partial_dir, complete_dir, output_dir):
    partial_dir, complete_dir, output_dir = map(Path, (partial_dir, complete_dir, output_dir))
    configs = [json.loads((directory/'run_config.json').read_text(encoding='utf-8'))
               for directory in (partial_dir, complete_dir)]
    partial, complete = configs
    if partial['status'] != 'running' or complete['status'] != 'complete':
        raise ValueError('Expected a timed-out running run and a completed continuation')
    if partial['models'] != ['fusion_full'] or complete['models'] != ['fusion_full']:
        raise ValueError('Only fusion_full runs can be combined here')
    if any(config['evaluation_scope'] != 'held_out_test' or config['validation_only']
           or config['smoke'] for config in configs):
        raise ValueError('Both runs must evaluate the held-out test split')
    for field in PROVENANCE_FIELDS:
        if partial[field] != complete[field]:
            raise ValueError(f'Incompatible run provenance: {field}')

    frames = []
    for directory in (partial_dir, complete_dir):
        frame = pd.read_csv(directory/'robustness_comparison.csv')
        if not frame.Model.eq('fusion_full').all():
            raise ValueError(f'Unexpected model in {directory}')
        if not frame.seed.isin(configs[len(frames)]['seeds']).all():
            raise ValueError(f'Unexpected seed in {directory}')
        frames.append(frame)
    combined = pd.concat(frames, ignore_index=True).sort_values(['seed', 'scenario'])
    if combined.duplicated(['Model', 'seed', 'scenario']).any():
        raise ValueError('Duplicate model/seed/scenario result')
    if set(combined.seed) != {42, 43, 44} or len(combined) != 15:
        raise ValueError('Need exactly five scenarios for each of seeds 42, 43, 44')
    if set(combined.scenario) != SCENARIOS or not combined.split.eq('test').all():
        raise ValueError('Unexpected scenario or evaluation split')
    if not combined.protocol.eq('same_checkpoint_zero_vector').all():
        raise ValueError('Missing-modality protocols differ')
    if any(set(group.scenario) != SCENARIOS for _, group in combined.groupby('seed')):
        raise ValueError('A seed is missing a scenario')
    if not combined.loc[combined.scenario.eq('full'), 'MAE_degradation_pct'].abs().lt(1e-8).all():
        raise ValueError('Full-modality degradation must be zero within each seed')

    output_dir.mkdir(parents=True, exist_ok=True)
    combined.to_csv(output_dir/'robustness_seed_results.csv', index=False)
    metrics = ['MAE', 'RMSE', 'wMAPE (%)', 'sMAPE (%)', 'MAE_degradation_pct']
    summary = combined.groupby('scenario')[metrics].agg(['mean', 'std', 'count'])
    summary.columns = ['_'.join(column) for column in summary.columns]
    summary.reset_index().to_csv(output_dir/'robustness_summary.csv', index=False)
    manifest = {
        'status': 'recovered_complete',
        'protocol': 'same_checkpoint_zero_vector',
        'split': 'test',
        'seeds': [42, 43, 44],
        'sources': [{'run_id': config['run_id'], 'status': config['status'],
                     'path': str(directory)}
                    for config, directory in zip(configs, (partial_dir, complete_dir))],
        'provenance': {field: partial[field] for field in PROVENANCE_FIELDS},
    }
    (output_dir/'recovery_manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return output_dir


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('partial_dir')
    parser.add_argument('complete_dir')
    parser.add_argument('output_dir')
    args = parser.parse_args()
    print(merge(args.partial_dir, args.complete_dir, args.output_dir))
