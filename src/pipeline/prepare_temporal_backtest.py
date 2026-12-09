"""Prepare retrospective temporal folds with train-only product selection.

This reuses aggregated weekly transactions, never the old 8k selection. The
folds are historical stress tests because the original test was already read.
"""
import argparse
import hashlib
from pathlib import Path

import pandas as pd

from src.config import DataConfig, file_sha256, write_json
from src.data.select_articles import select_articles


FOLDS = {
    'fold_2019w52': ('2019-12-29', '2020-03-22', '2020-06-14'),
    'fold_2020w06': ('2020-02-09', '2020-05-03', '2020-07-26'),
    'fold_2020w14': ('2020-04-05', '2020-06-28', '2020-09-20'),
}


def prepare_temporal_backtest(raw_data_dir, aggregation_data_dir, output_dir,
                              *, sample_size=8000, seed=42):
    raw, aggregated, output = map(Path, (raw_data_dir, aggregation_data_dir, output_dir))
    if not (raw/'articles.csv').is_file():
        raise FileNotFoundError(raw/'articles.csv')
    for name in ('weekly_sales_all.csv', 'week_calendar.csv'):
        if not (aggregated/name).is_file():
            raise FileNotFoundError(aggregated/name)
    if sample_size < 1:
        raise ValueError('sample_size must be positive')
    output.mkdir(parents=True, exist_ok=True)
    old_selection = aggregated/'selected_articles.csv'
    old_ids = (set(pd.read_csv(old_selection, usecols=['article_id'],
                               dtype={'article_id': str}).article_id)
               if old_selection.is_file() else set())
    folds, selected_tables = {}, []
    for name, (train_end, val_end, test_end) in FOLDS.items():
        config = DataConfig(train_end=train_end, val_end=val_end,
                            target_sample_size=sample_size, seed=seed)
        folder = output/name
        summary = select_articles(raw, folder, config, aggregation_data_dir=aggregated,
                                  evaluation_end=test_end)
        if len(summary['splits']) != 3 or summary['n_selected_articles'] != sample_size:
            raise ValueError(f'Incomplete fold or insufficient eligible articles: {name}')
        selected = pd.read_csv(folder/'selected_articles.csv', dtype={'article_id': str})
        selected_tables.append(selected)
        folds[name] = {
            'train_end': train_end, 'val_end': val_end, 'test_end': test_end,
            'selected_count': len(selected), 'candidates': summary['n_candidates'],
            'split_weeks': summary['splits'],
            'selected_articles_sha256': file_sha256(folder/'selected_articles.csv'),
            'dataset_index_sha256': file_sha256(folder/'dataset_index.csv'),
            'stage1_summary_sha256': file_sha256(folder/'stage1_summary.json'),
            'old_embedding_selection_overlap': len(set(selected.article_id) & old_ids),
        }
    union = pd.concat(selected_tables, ignore_index=True).drop_duplicates('article_id')
    union = union.sort_values('article_id').reset_index(drop=True)
    union_path = output/'union_selected_articles.csv'
    union.to_csv(union_path, index=False)
    union_ids = union.article_id.tolist()
    write_json(output/'backtest_manifest.json', {
        'schema_version': 1, 'status': 'stage1_complete',
        'evaluation_scope': 'retrospective_temporal_backtest',
        'independent_final_holdout': False,
        'selection_policy': 'per-fold train-only 20 active weeks, 50 transactions; stratified by product group',
        'sample_size_per_fold': sample_size, 'selection_seed': seed,
        'folds': folds, 'union_article_count': len(union_ids),
        'union_article_ids_sha256': hashlib.sha256('\n'.join(union_ids).encode()).hexdigest(),
        'union_new_articles_vs_old_selection': len(set(union_ids) - old_ids),
        'union_selected_articles_sha256': file_sha256(union_path),
        'aggregation_sha256': {name: file_sha256(aggregated/name)
                               for name in ('weekly_sales_all.csv', 'week_calendar.csv')},
        'articles_sha256': file_sha256(raw/'articles.csv'),
        'embedding_policy': 'extract one pinned CLIP/MiniLM embedding bundle for full union; subset per fold',
    })
    return output/'backtest_manifest.json'


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw-data-dir', default='raw_data')
    parser.add_argument('--aggregation-data-dir', default='processed_data/v2')
    parser.add_argument('--output-dir', default='results/temporal-backtest/inputs')
    parser.add_argument('--sample-size', type=int, default=8000)
    args = parser.parse_args()
    print(prepare_temporal_backtest(args.raw_data_dir, args.aggregation_data_dir,
                                    args.output_dir, sample_size=args.sample_size))
