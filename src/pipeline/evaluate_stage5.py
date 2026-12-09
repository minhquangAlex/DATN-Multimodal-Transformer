"""Post-hoc Stage 5 evaluation from the completed version 33 checkpoints.

All missing-rate masks are assigned once per article, so a product keeps the
same availability across every rolling forecast origin and every model.
"""
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader, Dataset, Subset

from src.config import file_sha256, write_json
from src.data.dataset import HMDataModule
from src.pipeline.train_stage4 import _model
from src.pipeline.train_stage5 import EXPERIMENTS
from src.utils.metrics import evaluate_all_metrics, metric_table
from src.utils.trainer import BaseTrainer, prediction_frame


SCENARIOS = ('missing_image', 'missing_text', 'missing_image_text', 'partial_history')
HISTORY_SCENARIOS = {'partial_history_3': 3, 'partial_history': 6,
                     'partial_history_9': 9}
RATES = (0.0, 0.1, 0.25, 0.5, 0.75, 1.0)


class MissingArticleDataset(Dataset):
    """Apply a fixed missingness plan without changing the underlying dataset."""

    def __init__(self, base, article_ids, scenario):
        if scenario not in SCENARIOS and scenario not in HISTORY_SCENARIOS:
            raise ValueError(f'Unknown missing scenario: {scenario}')
        self.base, self.article_ids, self.scenario = base, set(article_ids), scenario

    def __len__(self):
        return len(self.base)

    def __getitem__(self, index):
        sample = dict(self.base[index])
        selected = sample['article_id'] in self.article_ids
        if self.scenario in HISTORY_SCENARIOS:
            mask = torch.ones_like(sample['history'], dtype=torch.bool)
            if selected:
                keep = HISTORY_SCENARIOS[self.scenario]
                if keep >= len(mask):
                    raise ValueError('Partial history must keep fewer than L weeks')
                mask[:-keep] = False
            sample['history_mask'] = mask
            return sample
        if not selected:
            return sample
        if self.scenario in ('missing_image', 'missing_image_text'):
            sample['image_available'] = False
        if self.scenario in ('missing_text', 'missing_image_text'):
            sample['text_available'] = False
        return sample


def _one_run(root, name):
    folders = [p for p in (root/name).iterdir()
               if p.is_dir() and (p/'run_config.json').is_file()]
    if len(folders) != 1:
        raise ValueError(f'{name}: expected one saved run, found {folders}')
    path = folders[0]
    config = json.loads((path/'run_config.json').read_text(encoding='utf-8'))
    if config.get('status') != 'complete' or config.get('stage') != 5:
        raise ValueError(f'{name}: require completed Stage 5 run')
    if config.get('models') != ['fusion_full'] or set(config.get('seeds', [])) != {42, 43, 44}:
        raise ValueError(f'{name}: expected fusion_full and seeds 42, 43, 44')
    if (config.get('missing_strategy'), config.get('train_dropout')) != EXPERIMENTS[name]:
        raise ValueError(f'{name}: checkpoint training protocol changed')
    return path, config


def _check_metric(current, saved, label):
    for metric in ('MAE', 'RMSE', 'wMAPE (%)'):
        if not np.isclose(current[metric], saved[metric], rtol=0, atol=5e-4):
            raise ValueError(f'{label}: {metric} differs from version 33: '
                             f'{current[metric]} vs {saved[metric]}')


def _loader(dataset, batch_size):
    return DataLoader(dataset, batch_size=batch_size, shuffle=False, num_workers=0,
                      pin_memory=torch.cuda.is_available())


def _save_breakdown(path, actual, prediction, ids, origins, article_metadata,
                    experiment, seed, scenario):
    frame = prediction_frame(actual, prediction, ids, origins)
    frame = frame.merge(article_metadata, on='article_id', validate='many_to_one')
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, compression='gzip')
    tables = []
    for column in ('horizon', 'product_group_name', 'sparsity_group'):
        table = metric_table(frame, [column]).rename(columns={column: 'group_value'})
        table['group_type'], table['experiment'] = column, experiment
        table['seed'], table['scenario'] = seed, scenario
        tables.append(table)
    return pd.concat(tables, ignore_index=True)


def evaluate_stage5_v33(*, processed_data_dir, embeddings_dir, saved_full_dir,
                        output_dir, mask_seed=2026, batch_size=512, require_gpu=True,
                        rates=RATES, additional_run=None,
                        scenarios=SCENARIOS):
    """Reuse nine checkpoints; never fit a model or tune on the held-out test."""
    processed, embeddings = Path(processed_data_dir), Path(embeddings_dir)
    root, output = Path(saved_full_dir), Path(output_dir)
    rates = tuple(float(x) for x in rates)
    if not rates or rates[0] != 0 or rates[-1] != 1 or any(a >= b for a, b in zip(rates, rates[1:])):
        raise ValueError('rates must increase from 0 to 1')
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    if require_gpu and device != 'cuda':
        raise RuntimeError('Enable GPU for Stage 5 checkpoint reanalysis')
    runs = {name: _one_run(root, name) for name in EXPERIMENTS}
    if additional_run is not None:
        extra_path = Path(additional_run)
        extra_config = json.loads((extra_path/'run_config.json').read_text(encoding='utf-8'))
        if (extra_config.get('status') != 'complete' or extra_config.get('stage') != 5 or
                extra_config.get('models') != ['fusion_full'] or
                set(extra_config.get('seeds', [])) != {42, 43, 44} or
                extra_config.get('missing_strategy') != 'zero' or
                extra_config.get('train_dropout') != {'image': .3, 'text': .3, 'history': .3}):
            raise ValueError('Additional run must be completed p=0.3 zero-mask, seeds 42/43/44')
        runs['dropout_zero_p03'] = (extra_path, extra_config)
    scenarios = tuple(scenarios)
    if not scenarios or set(scenarios) - (set(SCENARIOS) | set(HISTORY_SCENARIOS)):
        raise ValueError('Unknown or empty scenario list')
    reference = runs['full_training'][1]
    input_hashes = {name: file_sha256(processed/name) for name in
                    ('selected_articles.csv', 'dataset_index.csv', 'stage1_summary.json')}
    embedding_hash = file_sha256(embeddings/'metadata.json')
    for name, (_, config) in runs.items():
        if config['data_hashes'] != input_hashes or config['embedding_metadata_sha256'] != embedding_hash:
            raise ValueError(f'{name}: Stage 1/2 inputs differ from version 33')
        for key in ('complete_article_ids_sha256', 'split_summary', 'seq_len',
                    'pred_len', 'target_transform', 'forecast_protocol'):
            if config[key] != reference[key]:
                raise ValueError(f'{name}: incompatible {key}')
        source_root = Path(__file__).resolve().parents[1]
        for relative in ('models/multimodal_transformer.py', 'utils/metrics.py'):
            if config['source_hashes'].get(relative) != file_sha256(source_root/relative):
                raise ValueError(f'{name}: model or metric implementation differs: {relative}')
    dm = HMDataModule(
        dataset_index_path=processed/'dataset_index.csv',
        image_emb_path=embeddings/'image/image_embeddings.pt',
        text_emb_path=embeddings/'text/text_embeddings.pt',
        metadata_path=embeddings/'metadata.json', seq_len=reference['seq_len'],
        pred_len=reference['pred_len'], batch_size=batch_size,
        use_embeddings=True, complete_modalities_only=True,
    )
    dm.setup()
    article_hash = hashlib.sha256('\n'.join(dm.article_ids).encode('utf-8')).hexdigest()
    if article_hash != reference['complete_article_ids_sha256']:
        raise ValueError('Complete-case article cohort differs from version 33')
    rng = np.random.default_rng(mask_seed)
    article_order = rng.permutation(dm.article_ids).tolist()
    article_sets = {rate: set(article_order[:round(rate*len(article_order))]) for rate in rates}
    selected = pd.read_csv(processed/'selected_articles.csv', dtype={'article_id': str})
    val_start = dm.val_dataset.origins[0]
    zero_fraction = (dm.train_dataset.sales[:, :val_start] == 0).mean(axis=1)
    metadata = selected[['article_id', 'product_group_name']].merge(pd.DataFrame({
        'article_id': dm.article_ids,
        'sparsity_group': np.where(zero_fraction < .5, 'zero_fraction<0.5', 'zero_fraction>=0.5'),
    }), on='article_id', validate='one_to_one')
    if len(metadata) != len(dm.article_ids):
        raise ValueError('Product metadata does not cover the complete-case cohort')
    output.mkdir(parents=True, exist_ok=True)
    manifest = {
        'status': 'running', 'source_version': 33, 'protocol': 'same_checkpoint_post_hoc',
        'mask_seed': mask_seed, 'rates': rates, 'mask_order_sha256': hashlib.sha256(
            '\n'.join(article_order).encode('utf-8')).hexdigest(),
        'masked_article_counts': {str(rate): len(ids) for rate, ids in article_sets.items()},
        'scenarios': scenarios, 'device': device, 'data_hashes': input_hashes,
        'embedding_metadata_sha256': embedding_hash,
        'complete_article_ids_sha256': article_hash,
        'source_runs': {name: {'run_id': config['run_id'], 'checkpoint_sha256': {
            str(seed): file_sha256(path/'checkpoints'/f'seed{seed}'/'best_fusion_full.pt')
            for seed in config['seeds']}} for name, (path, config) in runs.items()},
    }
    write_json(output/'run_config.json', manifest)
    write_json(output/'mask_plan.json', {'mask_seed': mask_seed, 'article_order': article_order,
                                        'rates': rates, 'cohort_sha256': article_hash})
    rows, breakdowns, natural_rows = [], [], []
    started = time.perf_counter()
    try:
        # The 26 genuinely image-missing articles are evaluated separately.
        all_dm = HMDataModule(
            dataset_index_path=processed/'dataset_index.csv',
            image_emb_path=embeddings/'image/image_embeddings.pt',
            text_emb_path=embeddings/'text/text_embeddings.pt',
            metadata_path=embeddings/'metadata.json', seq_len=reference['seq_len'],
            pred_len=reference['pred_len'], batch_size=batch_size,
            use_embeddings=True, complete_modalities_only=False,
        )
        all_dm.setup()
        missing_ids = sorted(set(all_dm.article_ids) - set(dm.article_ids))
        if not missing_ids:
            raise ValueError('No naturally image-missing products found')
        flags = all_dm.test_dataset
        if any(flags.image_available[all_dm.article_ids.index(key)] or
               not flags.text_available[all_dm.article_ids.index(key)] for key in missing_ids):
            raise ValueError('Natural missing cohort must have text and no image')
        indices = [origin*len(all_dm.article_ids) + all_dm.article_ids.index(key)
                   for origin in range(len(flags.origins)) for key in missing_ids]
        natural_loader = _loader(Subset(flags, indices), batch_size)
        manifest['natural_missing_image_count'] = len(missing_ids)
        manifest['natural_missing_image_ids_sha256'] = hashlib.sha256(
            '\n'.join(missing_ids).encode('utf-8')).hexdigest()
        for name, (run_dir, config) in runs.items():
            saved_full = pd.read_csv(run_dir/'model_results.csv').set_index('seed')
            saved_robust = pd.read_csv(run_dir/'robustness_comparison.csv').set_index(['seed', 'scenario'])
            for seed in config['seeds']:
                torch.manual_seed(seed)
                model = _model('fusion_full', dm, reference['seq_len'], reference['pred_len'],
                               missing_strategy=config['missing_strategy']).to(device)
                checkpoint = torch.load(run_dir/'checkpoints'/f'seed{seed}'/'best_fusion_full.pt',
                                        map_location=device, weights_only=True)
                model.load_state_dict(checkpoint['model_state_dict'])
                trainer = BaseTrainer(model, device=device, target_transform='log1p',
                                      checkpoint_dir=output/'inference_state', model_name='fusion_full')
                actual, prediction, ids, origins = trainer.predict(dm.test_dataloader())
                full_metrics = evaluate_all_metrics(actual, prediction)
                _check_metric(full_metrics, saved_full.loc[seed], f'{name}/seed{seed}/full')
                breakdowns.append(_save_breakdown(
                    output/'predictions'/name/f'seed{seed}_full.csv.gz',
                    actual, prediction, ids, origins, metadata, name, seed, 'full'))
                for scenario in scenarios:
                    for rate in rates:
                        if scenario in ('partial_history_3', 'partial_history_9') and rate not in (0, 1):
                            continue
                        if rate == 0:
                            metrics = full_metrics
                        else:
                            masked = MissingArticleDataset(dm.test_dataset, article_sets[rate], scenario)
                            targets, preds, sample_ids, sample_origins = trainer.predict(_loader(masked, batch_size))
                            metrics = evaluate_all_metrics(targets, preds)
                            if rate == 1:
                                if scenario in SCENARIOS:
                                    _check_metric(metrics, saved_robust.loc[(seed, scenario)],
                                                  f'{name}/seed{seed}/{scenario}')
                                breakdowns.append(_save_breakdown(
                                    output/'predictions'/name/f'seed{seed}_{scenario}.csv.gz',
                                    targets, preds, sample_ids, sample_origins,
                                    metadata, name, seed, scenario))
                        rows.append({'experiment': name, 'seed': seed, 'scenario': scenario,
                                     'missing_fraction': rate,
                                     'masked_articles': len(article_sets[rate]), **metrics,
                                     'MAE_degradation_pct': 100*(metrics['MAE']/full_metrics['MAE']-1)})
                    pd.DataFrame(rows).to_csv(output/'missing_rate_seed_results.csv', index=False)
                natural_actual, natural_pred, natural_keys, natural_origins = trainer.predict(natural_loader)
                natural_metrics = evaluate_all_metrics(natural_actual, natural_pred)
                natural_rows.append({'experiment': name, 'seed': seed, 'n_articles': len(missing_ids),
                                     'n_predictions': natural_actual.size, **natural_metrics})
                prediction_frame(natural_actual, natural_pred, natural_keys, natural_origins).to_csv(
                    output/'predictions'/name/f'seed{seed}_natural_missing_image.csv.gz',
                    index=False, compression='gzip')
                pd.DataFrame(natural_rows).to_csv(output/'natural_missing_image.csv', index=False)
                print(f'Stage 5 reanalysis: {name} seed {seed} complete', flush=True)
        pd.concat(breakdowns, ignore_index=True).to_csv(output/'breakdown_metrics.csv', index=False)
        rate_summary = pd.DataFrame(rows).groupby(['experiment', 'scenario', 'missing_fraction'])[
            ['MAE', 'RMSE', 'wMAPE (%)', 'MAE_degradation_pct']].agg(['mean', 'std', 'count'])
        rate_summary.columns = ['_'.join(col) for col in rate_summary.columns]
        rate_summary.reset_index().to_csv(output/'missing_rate_summary.csv', index=False)
        manifest['status'] = 'complete'
    except Exception as exc:
        manifest['status'], manifest['error'] = 'failed', str(exc)
        raise
    finally:
        manifest['elapsed_seconds'] = time.perf_counter() - started
        write_json(output/'run_config.json', manifest)
    return output
