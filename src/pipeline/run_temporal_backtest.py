"""GPU pilot and locked, retrospective fold experiments.

The historical folds are not an independent final holdout. Product selection
and embedding metadata must match each fold; old 8k embeddings are rejected.
"""
import json
from pathlib import Path

import torch

from src.config import file_sha256, write_json
from src.features.extract_embeddings import extract_embeddings
from src.pipeline.train_stage4 import run_stage4


FOLD_NAMES = ('fold_2019w52', 'fold_2020w06', 'fold_2020w14')
PRIMARY_MODELS = ('fusion_sales', 'fusion_sales_image', 'fusion_sales_text', 'fusion_full')
LOCKED_SEEDS = (42, 43, 44, 45, 46)
MISSING_EXPERIMENTS = {
    'dropout_zero_p02': ('zero', {'image': .2, 'text': .2, 'history': .2}),
    'dropout_zero_p03': ('zero', {'image': .3, 'text': .3, 'history': .3}),
    'dropout_learned_p02': ('learned', {'image': .2, 'text': .2, 'history': .2}),
}


def _verified_fold(folder, fold_name):
    folder = Path(folder)
    manifest = json.loads((folder.parent/'backtest_manifest.json').read_text(encoding='utf-8'))
    if manifest.get('status') != 'stage1_complete' or fold_name not in manifest.get('folds', {}):
        raise ValueError('Require a prepared retrospective fold')
    info = manifest['folds'][fold_name]
    for name, key in [('selected_articles.csv', 'selected_articles_sha256'),
                      ('dataset_index.csv', 'dataset_index_sha256'),
                      ('stage1_summary.json', 'stage1_summary_sha256')]:
        if file_sha256(folder/name) != info[key]:
            raise ValueError(f'Fold Stage 1 hash mismatch: {folder/name}')
    summary = json.loads((folder/'stage1_summary.json').read_text(encoding='utf-8'))
    if (summary['selection_period'] != 'train only' or
            summary['config']['train_end'] != info['train_end'] or
            summary['config']['val_end'] != info['val_end'] or
            summary['evaluation_end'] != info['test_end'] or
            summary['splits']['val']['n_weeks'] != 12 or
            summary['splits']['test']['n_weeks'] != 12):
        raise ValueError(f'Fold temporal selection or split mismatch: {fold_name}')
    return info


def _verified_embedding(selected_path, embedding_dir):
    embedding_dir = Path(embedding_dir)
    metadata = json.loads((embedding_dir/'metadata.json').read_text(encoding='utf-8'))
    if (metadata.get('validation') != 'passed' or
            metadata.get('selected_articles_sha256') != file_sha256(selected_path) or
            not metadata.get('image_revision_resolved') or
            not metadata.get('text_revision_resolved')):
        raise ValueError('Fold embeddings must be verified and pinned to this selection')
    return metadata


def run_temporal_pilot(inputs_dir, images_dir, output_dir,
                       *, fold_name='fold_2019w52', batch_size=64):
    """Extract the fold's own embeddings, then fit two models on validation only."""
    if fold_name not in FOLD_NAMES:
        raise ValueError(f'Choose a fold from {FOLD_NAMES}')
    if not torch.cuda.is_available():
        raise RuntimeError('Enable a Kaggle GPU before the fold embedding/training pilot')
    inputs, output = Path(inputs_dir), Path(output_dir)
    fold = inputs/fold_name
    info = _verified_fold(fold, fold_name)
    embeddings = output/'embeddings'
    selected = fold/'selected_articles.csv'
    if (embeddings/'metadata.json').is_file():
        _verified_embedding(selected, embeddings)
    else:
        extract_embeddings(selected, images_dir, embeddings,
                           batch_size=batch_size, max_missing_image_fraction=.05)
    metadata = _verified_embedding(selected, embeddings)
    result = run_stage4(
        processed_data_dir=fold, embeddings_dir=embeddings,
        output_dir=output/'validation', models=('fusion_sales', 'fusion_full'),
        seeds=(42,), seq_len=12, pred_len=2, batch_size=256,
        epochs=3, patience=2, require_gpu=True, validation_only=True,
    )
    config = json.loads((result/'run_config.json').read_text(encoding='utf-8'))
    if config['status'] != 'validation_complete':
        raise ValueError('Temporal pilot did not finish validation')
    write_json(output/'pilot_manifest.json', {
        'status': 'validation_complete', 'scope': 'retrospective_pilot_no_test',
        'fold': fold_name, 'fold_info': info,
        'embedding_metadata_sha256': file_sha256(embeddings/'metadata.json'),
        'image_revision_resolved': metadata['image_revision_resolved'],
        'text_revision_resolved': metadata['text_revision_resolved'],
        'validation_run_id': config['run_id'],
        'validation_result_sha256': file_sha256(result/'validation_results.csv'),
    })
    return result


def run_temporal_fold(inputs_dir, embeddings_dir, output_dir, *, fold_name, task_name,
                      epochs=30, patience=5, batch_size=256):
    """Run the predeclared four-model and missing-modality comparisons for one fold.

    Call this only after inspecting the pilot and preparing a pinned union
    embedding bundle for each fold. The test is still historical and reused.
    """
    if fold_name not in FOLD_NAMES:
        raise ValueError(f'Choose a fold from {FOLD_NAMES}')
    if not torch.cuda.is_available():
        raise RuntimeError('Enable a Kaggle GPU for fold training')
    inputs, embeddings, output = map(Path, (inputs_dir, embeddings_dir, output_dir))
    fold = inputs/fold_name
    info = _verified_fold(fold, fold_name)
    metadata = _verified_embedding(fold/'selected_articles.csv', embeddings)
    if not metadata.get('union_embedding_metadata_sha256'):
        raise ValueError('Full backtest requires a common pinned union embedding bundle')
    output.mkdir(parents=True, exist_ok=True)
    tasks = {'modalities': (4, PRIMARY_MODELS, 'zero', {})}
    tasks.update({name: (5, ('fusion_full',), strategy, dropout)
                  for name, (strategy, dropout) in MISSING_EXPERIMENTS.items()})
    if task_name not in tasks:
        raise ValueError(f'Choose one task per Kaggle version from {tuple(tasks)}')
    stage, models, strategy, dropout = tasks[task_name]
    result = run_stage4(
        processed_data_dir=fold, embeddings_dir=embeddings,
        output_dir=output/task_name, models=models, seeds=LOCKED_SEEDS,
        seq_len=12, pred_len=2, batch_size=batch_size,
        epochs=epochs, patience=patience, require_gpu=True,
        stage=stage, missing_strategy=strategy, train_dropout=dropout,
    )
    config = json.loads((result/'run_config.json').read_text(encoding='utf-8'))
    if config['status'] != 'complete':
        raise ValueError(f'Incomplete historical fold run: {task_name}')
    write_json(output/'backtest_run.json', {
        'status': 'complete', 'scope': 'retrospective_temporal_backtest',
        'fold': fold_name, 'task': task_name, 'fold_info': info,
        'embedding_metadata_sha256': file_sha256(embeddings/'metadata.json'),
        'image_revision_resolved': metadata['image_revision_resolved'],
        'text_revision_resolved': metadata['text_revision_resolved'],
        'primary_metric': 'test MAE in original sales units',
        'seeds': list(LOCKED_SEEDS), 'run_id': config['run_id'],
        'run_config_sha256': file_sha256(result/'run_config.json'),
        'seed_summary_sha256': file_sha256(result/'seed_summary.csv'),
    })
    return result
