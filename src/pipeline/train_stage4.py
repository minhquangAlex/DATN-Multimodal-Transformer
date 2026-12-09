"""Comparable Stage 4 fusion experiments on complete-modality articles."""
import argparse
from datetime import datetime, timezone
import importlib.metadata
import platform
from pathlib import Path
import time
import uuid

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader, Subset

from src.config import file_sha256, write_json
from src.data.dataset import HMDataModule
from src.models.baselines import SimpleMultimodalBaseline
from src.models.multimodal_transformer import MultimodalSalesTransformer
from src.models.sales_transformer import SalesTransformer
from src.utils.metrics import evaluate_all_metrics, metric_table
from src.utils.reproducibility import seed_everything
from src.utils.trainer import BaseTrainer


MODEL_NAMES = ('sales_transformer', 'multimodal_mlp', 'fusion_sales',
               'fusion_sales_image', 'fusion_sales_text', 'fusion_full')
FUSION_INPUTS = {
    'fusion_sales': 'sales', 'fusion_sales_image': 'sales_image',
    'fusion_sales_text': 'sales_text', 'fusion_full': 'full',
}

MISSING_SCENARIOS = {
    'full': {},
    'missing_image': {'image': False},
    'missing_text': {'text': False},
    'missing_image_text': {'image': False, 'text': False},
    'partial_history': {'history_keep_weeks': 6},
}


def _model(name, dm, seq_len, pred_len, missing_strategy='zero'):
    image_dim, text_dim = dm.train_dataset.image_dim, dm.train_dataset.text_dim
    if name == 'sales_transformer':
        return SalesTransformer(pred_len=pred_len)
    if name == 'multimodal_mlp':
        return SimpleMultimodalBaseline(seq_len, pred_len, image_dim, text_dim)
    return MultimodalSalesTransformer(
        seq_len, pred_len, image_dim, text_dim, modalities=FUSION_INPUTS[name],
        missing_strategy=missing_strategy,
    )


def _smoke_loader(dataset, batch_size, seed):
    # Small deterministic sample across the whole split. Profiling only, never report metrics.
    count = min(len(dataset), 2 * batch_size)
    indices = np.random.default_rng(seed).choice(len(dataset), size=count, replace=False)
    return DataLoader(Subset(dataset, indices.tolist()), batch_size=batch_size,
                      generator=torch.Generator().manual_seed(seed))


def run_stage4(processed_data_dir='processed_data/v2', embeddings_dir='embeddings/v2',
               output_dir='results/stage4', models=MODEL_NAMES, seeds=(42, 43, 44),
               seq_len=12, pred_len=2, batch_size=256, epochs=30, patience=5,
               num_workers=0, device=None, learning_rate=1e-3, smoke=False,
               require_gpu=False, validation_only=False, stage=4,
               missing_strategy='zero', train_dropout=None):
    models, seeds = list(models), list(seeds)
    if stage not in (4, 5) or (stage == 4 and (missing_strategy != 'zero' or train_dropout)):
        raise ValueError('Stage 4 protocol must remain unchanged')
    if not models or len(models) != len(set(models)) or set(models) - set(MODEL_NAMES):
        raise ValueError(f'Choose unique models from {MODEL_NAMES}')
    if not seeds or len(seeds) != len(set(seeds)):
        raise ValueError('Provide distinct seeds')
    if min(seq_len, pred_len, batch_size, epochs, patience) < 1 or num_workers < 0:
        raise ValueError('Invalid training or window setting')
    if learning_rate not in (1e-3, 3e-4):
        raise ValueError('Stage 4 learning rate must be 1e-3 or 3e-4')
    if smoke and validation_only:
        raise ValueError('smoke and validation_only are separate run modes')
    actual_device = torch.device(device or ('cuda' if torch.cuda.is_available() else 'cpu'))
    if actual_device.type == 'cuda' and not torch.cuda.is_available():
        raise RuntimeError('CUDA was requested but is unavailable')
    if require_gpu and actual_device.type != 'cuda':
        raise RuntimeError('Stage 4 Kaggle run requires GPU; enable an accelerator first')

    processed, embeddings = Path(processed_data_dir), Path(embeddings_dir)
    dm = HMDataModule(
        dataset_index_path=processed/'dataset_index.csv',
        image_emb_path=embeddings/'image/image_embeddings.pt',
        text_emb_path=embeddings/'text/text_embeddings.pt',
        metadata_path=embeddings/'metadata.json', seq_len=seq_len,
        pred_len=pred_len, batch_size=batch_size, num_workers=num_workers,
        use_embeddings=True, require_full=False, complete_modalities_only=True,
    )
    # Validate all inputs and complete-case membership before creating a run.
    dm.setup()
    selected = pd.read_csv(processed/'selected_articles.csv', dtype={'article_id': str})
    metadata = selected[['article_id', 'product_group_name']].copy()
    train_start_of_val = dm.val_dataset.origins[0]
    train_zero_fraction = (dm.train_dataset.sales[:, :train_start_of_val] == 0).mean(axis=1)
    metadata = metadata.merge(pd.DataFrame({
        'article_id': dm.article_ids,
        'sparsity_group': np.where(train_zero_fraction < .5, 'zero_fraction<0.5', 'zero_fraction>=0.5'),
    }), on='article_id', validate='one_to_one')
    if len(metadata) != len(dm.article_ids):
        raise ValueError('Selected article metadata does not cover the Stage 4 subset')

    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '_' + uuid.uuid4().hex[:8]
    output = Path(output_dir)/run_id
    source_root = Path(__file__).resolve().parents[1]
    manifest = {
        'status': 'running', 'stage': stage, 'run_id': run_id, 'smoke': smoke,
        'missing_strategy': missing_strategy, 'train_dropout': train_dropout or {},
        'validation_only': validation_only,
        'evaluation_scope': ('smoke_subset' if smoke else
                             'full_validation' if validation_only else 'held_out_test'),
        'models': models, 'seeds': seeds, 'seq_len': seq_len, 'pred_len': pred_len,
        'batch_size': batch_size, 'epochs': epochs, 'patience': patience,
        'num_workers': num_workers, 'learning_rate': learning_rate,
        'target_transform': 'log1p', 'device': str(actual_device),
        'python': platform.python_version(),
        'packages': {name: importlib.metadata.version(name) for name in ('torch', 'numpy', 'pandas')},
        'data_hashes': {name: file_sha256(processed/name) for name in
                        ('selected_articles.csv', 'dataset_index.csv', 'stage1_summary.json')},
        'embedding_metadata_sha256': file_sha256(embeddings/'metadata.json'),
        'source_hashes': {str(p.relative_to(source_root)): file_sha256(p)
                          for p in sorted(source_root.rglob('*.py'))},
        'embedding_report': dm.embedding_report, 'complete_article_count': len(dm.article_ids),
        'complete_article_ids_sha256': None,
        'split_summary': dm.split_summary,
        'selection_policy': 'image_available AND text_available from verified v2 availability',
        'forecast_protocol': 'rolling origin; all H targets inside their split',
        'checkpoint_selection': 'validation MAE in original sales units',
        'metric_policy': 'original sales units; wMAPE and sMAPE in percent; undefined wMAPE blank',
    }
    import hashlib
    manifest['complete_article_ids_sha256'] = hashlib.sha256(
        '\n'.join(dm.article_ids).encode('utf-8')).hexdigest()
    write_json(output/'run_config.json', manifest)
    rows, details, validation_rows, robustness_rows = [], [], [], []
    started = time.perf_counter()
    try:
        for name in models:
            for seed in seeds:
                seed_everything(seed)
                dm.seed = seed
                model = _model(name, dm, seq_len, pred_len, missing_strategy).to(actual_device)
                manifest.setdefault('model_parameters', {})[name] = sum(p.numel() for p in model.parameters())
                trainer = BaseTrainer(
                    model, optimizer=torch.optim.Adam(model.parameters(), lr=learning_rate),
                    device=str(actual_device), checkpoint_dir=output/'checkpoints'/f'seed{seed}',
                    model_name=name, target_transform='log1p', train_dropout=train_dropout,
                )
                train_loader = (_smoke_loader(dm.train_dataset, batch_size, seed) if smoke
                                else dm.train_dataloader())
                val_loader = (_smoke_loader(dm.val_dataset, batch_size, seed) if smoke
                              else dm.val_dataloader())
                if actual_device.type == 'cuda':
                    torch.cuda.reset_peak_memory_stats(actual_device)
                fit_started = time.perf_counter()
                history = trainer.fit(train_loader, val_loader, epochs=epochs, patience=patience)
                best = min(history, key=lambda row: row['val_MAE'])
                validation_rows.append({
                    'Model': name, 'seed': seed, 'best_epoch': best['epoch'],
                    'best_val_MAE': best['val_MAE'],
                    'fit_seconds': time.perf_counter() - fit_started,
                    'epochs_ran': len(history),
                    'peak_gpu_memory_mb': (torch.cuda.max_memory_allocated(actual_device) / 2**20
                                           if actual_device.type == 'cuda' else None),
                })
                pd.DataFrame(validation_rows).to_csv(output/'validation_results.csv', index=False)
                if name == 'fusion_full' and not smoke:
                    evaluation_loader = dm.val_dataloader() if validation_only else dm.test_dataloader()
                    scenario_metrics = {}
                    for scenario, mask in MISSING_SCENARIOS.items():
                        if scenario == 'partial_history':
                            mask = {'history_keep_weeks': max(1, seq_len // 2)}
                        scenario_metrics[scenario] = trainer.evaluate(evaluation_loader, mask)
                    reference = scenario_metrics['full']['MAE']
                    for scenario, metrics in scenario_metrics.items():
                        robustness_rows.append({
                            'Model': name, 'seed': seed, 'scenario': scenario,
                            'protocol': ('same_checkpoint_learned_mask' if missing_strategy == 'learned'
                                         else 'same_checkpoint_zero_vector'),
                            'split': 'val' if validation_only else 'test',
                            'history_keep_weeks': max(1, seq_len // 2) if scenario == 'partial_history' else seq_len,
                            **metrics,
                            'MAE_degradation_pct': 100 * (metrics['MAE'] / reference - 1)
                            if reference else None,
                        })
                    pd.DataFrame(robustness_rows).to_csv(output/'robustness_comparison.csv', index=False)
                if smoke:
                    continue
                if validation_only:
                    continue
                frame = trainer.prediction_frame(dm.test_dataloader())
                frame = frame.merge(metadata, on='article_id', validate='many_to_one')
                frame['Model'], frame['seed'] = name, seed
                prediction_dir = output/'predictions'
                prediction_dir.mkdir(exist_ok=True)
                frame.to_csv(prediction_dir/f'{name}_seed{seed}.csv.gz', index=False)
                result = evaluate_all_metrics(frame.actual.to_numpy(), frame.prediction.to_numpy())
                rows.append({'Model': name, 'seed': seed, **result})
                for group in ('horizon', 'product_group_name', 'sparsity_group'):
                    table = metric_table(frame, [group]).rename(columns={group: 'group_value'})
                    table['group_type'], table['Model'], table['seed'] = group, name, seed
                    details.append(table)
                pd.DataFrame(rows).to_csv(output/'model_results.csv', index=False)
                pd.concat(details, ignore_index=True).to_csv(output/'detailed_metrics.csv', index=False)
                print({'Model': name, 'seed': seed, **result}, flush=True)
        if not smoke and not validation_only:
            metrics = ['MAE', 'RMSE', 'wMAPE (%)', 'sMAPE (%)']
            summary = pd.DataFrame(rows).groupby('Model')[metrics].agg(['mean', 'std', 'count'])
            summary.columns = ['_'.join(col) for col in summary.columns]
            summary.reset_index().to_csv(output/'seed_summary.csv', index=False)
        if validation_only:
            summary = pd.DataFrame(validation_rows).groupby('Model')['best_val_MAE'].agg(
                ['mean', 'std', 'count']).reset_index()
            summary.to_csv(output/'validation_summary.csv', index=False)
        manifest['status'] = ('smoke_complete' if smoke else
                              'validation_complete' if validation_only else 'complete')
        return output
    except Exception as exc:
        manifest.update(status='failed', error=str(exc))
        raise
    finally:
        manifest['elapsed_seconds'] = time.perf_counter() - started
        write_json(output/'run_config.json', manifest)
        print(f'Stage 4 results: {output}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--processed-data-dir', default='processed_data/v2')
    parser.add_argument('--embeddings-dir', default='embeddings/v2')
    parser.add_argument('--output-dir', default='results/stage4')
    parser.add_argument('--models', nargs='+', choices=MODEL_NAMES, default=list(MODEL_NAMES))
    parser.add_argument('--seeds', nargs='+', type=int, default=[42, 43, 44])
    parser.add_argument('--seq-len', type=int, default=12)
    parser.add_argument('--pred-len', type=int, default=2)
    parser.add_argument('--batch-size', type=int, default=256)
    parser.add_argument('--epochs', type=int, default=30)
    parser.add_argument('--patience', type=int, default=5)
    parser.add_argument('--num-workers', type=int, default=0)
    parser.add_argument('--device', default=None)
    parser.add_argument('--learning-rate', type=float, default=1e-3)
    parser.add_argument('--smoke', action='store_true')
    parser.add_argument('--validation-only', action='store_true')
    parser.add_argument('--require-gpu', action='store_true')
    run_stage4(**vars(parser.parse_args()))
