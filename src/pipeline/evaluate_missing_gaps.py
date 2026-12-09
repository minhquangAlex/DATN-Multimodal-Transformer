"""Phân tích bổ sung từ checkpoint đã lưu: không huấn luyện, không chọn lại mô hình.

1. Sales-only (và Fusion Sales) khi cắt lịch sử còn 9/6/3 tuần.
2. MAE và paired bootstrap tách theo "còn bán" / "không bán" trong 12 tuần trước mốc dự báo.
3. Trọng số chú ý của token CLS trong Fusion Full.

Tập test 2020 đã được dùng trong quá trình phát triển nên mọi so sánh ở đây là thăm dò.
Mỗi dự báo "đủ dữ liệu" và mỗi kịch bản đã có trong artifact cũ đều được đối chiếu lại
trước khi tin kết quả mới.
"""
import argparse
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
import torch

from src.config import file_sha256, write_json
from src.data.dataset import HMDataModule
from src.pipeline.evaluate_paired_evidence import _resample_weights
from src.pipeline.train_stage4 import _model
from src.utils.metrics import evaluate_all_metrics
from src.utils.trainer import BaseTrainer

SEEDS = (42, 43, 44)
SCENARIOS = {
    'full': {},
    'missing_image': {'image': False},
    'missing_text': {'text': False},
    'missing_image_text': {'image': False, 'text': False},
    'partial_history_9': {'history_keep_weeks': 9},
    'partial_history': {'history_keep_weeks': 6},
    'partial_history_3': {'history_keep_weeks': 3},
}
SALES_SCENARIOS = ('full', 'partial_history_9', 'partial_history', 'partial_history_3')
SALES_MODELS = ('sales_transformer', 'fusion_sales')
FUSION_RUNS = ('full_training', 'dropout_zero', 'dropout_zero_p03', 'dropout_learned')
ATTENTION_RUNS = ('full_training', 'dropout_zero', 'dropout_learned')
ATTENTION_SCENARIOS = ('full', 'missing_image_text', 'partial_history_3')
TOLERANCE = 5e-4


def _run_dir(path):
    path = Path(path)
    if (path/'run_config.json').is_file():
        return path
    found = [p for p in path.iterdir() if (p/'run_config.json').is_file()]
    if len(found) != 1:
        raise ValueError(f'Cần đúng một run đã lưu trong {path}, thấy {found}')
    return found[0]


def _config(path, hashes, embedding_hash):
    config = json.loads((path/'run_config.json').read_text(encoding='utf-8'))
    if (config.get('status') != 'complete' or config.get('data_hashes') != hashes
            or config.get('embedding_metadata_sha256') != embedding_hash):
        raise ValueError(f'{path}: run chưa hoàn tất hoặc khác dữ liệu đầu vào')
    return config


def _attention(model, batch_inputs):
    """Chạy lại encoder từng lớp để lấy trọng số chú ý; trả về (trọng số lớp, đầu ra)."""
    captured = {}
    handle = model.encoder.register_forward_pre_hook(lambda _, args: captured.update(tokens=args[0]))
    expected = model(**batch_inputs)
    handle.remove()
    tokens, weights = captured['tokens'], []
    for layer in model.encoder.layers:
        attended, weight = layer.self_attn(tokens, tokens, tokens, need_weights=True,
                                           average_attn_weights=True)
        tokens = layer.norm1(tokens + attended)
        tokens = layer.norm2(tokens + layer.linear2(layer.activation(layer.linear1(tokens))))
        weights.append(weight)
    rebuilt = model.head(tokens[:, 0])
    if not torch.allclose(rebuilt, expected, atol=1e-4):
        raise ValueError('Chạy lại encoder không khớp đầu ra của mô hình')
    return weights


def _token_mass(weights):
    """Phần chú ý của CLS dành cho CLS / 12 token bán hàng / ảnh / văn bản."""
    identity = torch.eye(weights[0].shape[1])
    rollout = identity
    for weight in weights:   # attention rollout: nối hai lớp, tính cả đường tắt residual
        rollout = (0.5*weight + 0.5*identity) @ rollout
    rows = {}
    for name, matrix in [*((f'layer{i}', w) for i, w in enumerate(weights, 1)), ('rollout', rollout)]:
        cls = matrix[:, 0]
        rows[name] = torch.stack([cls[:, 0], cls[:, 1:13].sum(1), cls[:, 13], cls[:, 14]], dim=1)
    return rows


def _bootstrap(delta, mask, products, origins):
    """Giống protocol ghép cặp của đề tài (sản phẩm × khối 2 origin), cho phép lọc nhóm mẫu."""
    # delta, mask: (số origin, số sản phẩm, H) -> ma trận sản phẩm × origin
    total = (delta*mask).sum(axis=2).T.astype(np.float32)
    count = mask.sum(axis=2).T.astype(np.float32)
    draws = ((products @ total)*origins).sum(axis=1)/((products @ count)*origins).sum(axis=1)
    return float(delta[mask].mean()), float(np.quantile(draws, .025)), float(np.quantile(draws, .975))


def run(*, processed_data_dir, embeddings_dir, stage4_dir, stage5_dir, stage5_p03_dir,
        reference_dir, output_dir, batch_size=2048, repetitions=400, bootstrap_seed=2026):
    processed, embeddings, output = Path(processed_data_dir), Path(embeddings_dir), Path(output_dir)
    if (output/'run_config.json').exists():
        raise FileExistsError(f'{output} đã có kết quả; chọn thư mục mới')
    stage4 = _run_dir(stage4_dir)
    fusion = {name: _run_dir(Path(stage5_dir)/name) for name in FUSION_RUNS if name != 'dropout_zero_p03'}
    fusion['dropout_zero_p03'] = _run_dir(stage5_p03_dir)
    hashes = {name: file_sha256(processed/name) for name in
              ('selected_articles.csv', 'dataset_index.csv', 'stage1_summary.json')}
    embedding_hash = file_sha256(embeddings/'metadata.json')
    config4 = _config(stage4, hashes, embedding_hash)
    configs = {name: _config(path, hashes, embedding_hash) for name, path in fusion.items()}
    source_root = Path(__file__).resolve().parents[1]
    # multimodal_transformer.py đã thêm mask học được sau Stage 4 nên so với hash của Stage 5;
    # checkpoint fusion_sales của Stage 4 được bảo đảm bằng bước đối chiếu dự báo "đủ dữ liệu".
    for relative in ('models/sales_transformer.py', 'utils/metrics.py'):
        if config4['source_hashes'][relative] != file_sha256(source_root/relative):
            raise ValueError(f'Mã {relative} đã khác lúc huấn luyện')
    relative = 'models/multimodal_transformer.py'
    for name, config in configs.items():
        if config['source_hashes'][relative] != file_sha256(source_root/relative):
            raise ValueError(f'{name}: mã {relative} đã khác lúc huấn luyện')

    dm = HMDataModule(
        dataset_index_path=processed/'dataset_index.csv',
        image_emb_path=embeddings/'image/image_embeddings.pt',
        text_emb_path=embeddings/'text/text_embeddings.pt',
        metadata_path=embeddings/'metadata.json', seq_len=12, pred_len=2,
        batch_size=batch_size, use_embeddings=True, complete_modalities_only=True)
    dm.setup()
    batches = list(dm.test_dataloader())
    dataset = dm.test_dataset
    n_articles, n_origins = len(dm.article_ids), len(dataset.origins)
    shape = (n_origins, n_articles, 2)
    actual = np.concatenate([b['target'].numpy() for b in batches]).reshape(shape)
    history = torch.cat([b['history'] for b in batches]).squeeze(-1).numpy()
    active = history.sum(axis=1) > 0
    groups = {'all': np.ones(len(active), bool), 'active': active, 'inactive': ~active}

    output.mkdir(parents=True, exist_ok=True)
    manifest = {
        'status': 'running', 'analysis': 'exploratory_missing_gaps_saved_checkpoints',
        'trained_anything': False, 'test_reused': True, 'device': 'cpu',
        'torch': torch.__version__, 'data_hashes': hashes, 'embedding_metadata_sha256': embedding_hash,
        'group_rule': 'active = tổng lượng bán 12 tuần trước mốc dự báo > 0 (không dùng tuần đích)',
        'group_sample_share': {k: float(v.mean()) for k, v in groups.items()},
        'bootstrap': {'repetitions': repetitions, 'seed': 'bootstrap_seed + seed huấn luyện',
                      'bootstrap_seed': bootstrap_seed, 'unit': 'sản phẩm × khối 2 origin'},
        'source_runs': {'stage4': config4['run_id'], **{k: c['run_id'] for k, c in configs.items()}},
        'source_sha256': {name: file_sha256(source_root/name) for name in
                          ('pipeline/evaluate_missing_gaps.py', 'utils/trainer.py', 'data/dataset.py')},
        'checkpoint_sha256': {},
    }
    write_json(output/'run_config.json', manifest)
    started = time.perf_counter()

    previous = pd.read_csv(Path(reference_dir)/'missing_rate_seed_results.csv')
    previous = previous[np.isclose(previous.missing_fraction, 1)].set_index(['experiment', 'seed', 'scenario'])
    saved4 = pd.read_csv(stage4/'model_results.csv').set_index(['Model', 'seed'])
    checks = []

    def check(label, value, expected):
        if abs(value-expected) > TOLERANCE:
            raise ValueError(f'{label}: {value:.6f} khác artifact {expected:.6f}')
        checks.append({'check': label, 'new_MAE': value, 'saved_MAE': expected})

    metrics, errors, attention = [], {}, []

    def record(model_name, seed, scenario, prediction):
        error = np.abs(actual-prediction)
        errors[(model_name, scenario, seed)] = error
        for group, flag in groups.items():
            mask = flag.reshape(n_origins, n_articles)
            metrics.append({'model': model_name, 'seed': seed, 'scenario': scenario, 'group': group,
                            'n_predictions': int(mask.sum())*2,
                            **evaluate_all_metrics(actual[mask], prediction[mask])})

    # Last Value để kiểm định RQ1 bằng cùng một phép bootstrap.
    last = np.repeat(history[:, -1:], 2, axis=1).reshape(shape)
    record('last_value', 0, 'full', last)

    jobs = [(name, stage4, name, SALES_SCENARIOS, 'zero') for name in SALES_MODELS]
    jobs += [(name, fusion[name], 'fusion_full', tuple(SCENARIOS), configs[name]['missing_strategy'])
             for name in FUSION_RUNS]
    for name, directory, architecture, scenarios, strategy in jobs:
        for seed in SEEDS:
            path = directory/'checkpoints'/f'seed{seed}'/f'best_{architecture}.pt'
            manifest['checkpoint_sha256'][f'{name}/seed{seed}'] = file_sha256(path)
            model = _model(architecture, dm, 12, 2, missing_strategy=strategy)
            model.load_state_dict(torch.load(path, map_location='cpu', weights_only=True)['model_state_dict'])
            trainer = BaseTrainer(model, device='cpu', checkpoint_dir=output/'inference_state',
                                  model_name=architecture)
            for scenario in scenarios:
                _, prediction, _, _ = trainer.predict(batches, SCENARIOS[scenario])
                record(name, seed, scenario, prediction.reshape(shape))
                value = float(errors[(name, scenario, seed)].mean())
                if name in SALES_MODELS and scenario == 'full':
                    check(f'{name}/seed{seed}/full', value, saved4.loc[(name, seed), 'MAE'])
                elif (name, seed, scenario) in previous.index:
                    check(f'{name}/seed{seed}/{scenario}', value, previous.loc[(name, seed, scenario), 'MAE'])
            if name in ATTENTION_RUNS:
                model.eval()
                with torch.inference_mode():
                    for scenario in ATTENTION_SCENARIOS:
                        parts = {}
                        for batch in batches:
                            inputs, _ = trainer._prepare_batch(batch, SCENARIOS[scenario])
                            for key, mass in _token_mass(_attention(model, inputs)).items():
                                parts.setdefault(key, []).append(mass.numpy())
                        for key, chunks in parts.items():
                            mass = np.concatenate(chunks)
                            for group, flag in groups.items():
                                cls, sales, image, text = mass[flag].mean(axis=0)
                                attention.append({'model': name, 'seed': seed, 'scenario': scenario,
                                                  'group': group, 'measure': key, 'cls': cls,
                                                  'sales_12_tokens': sales, 'image': image, 'text': text})
            print(f'{name} seed {seed} xong ({time.perf_counter()-started:.0f}s)', flush=True)

    table = pd.DataFrame(metrics)
    table.to_csv(output/'metrics_by_seed.csv', index=False)
    summary = table.groupby(['group', 'scenario', 'model'], sort=False)[
        ['MAE', 'RMSE', 'wMAPE (%)', 'n_predictions']].agg(
        {'MAE': ['mean', 'std'], 'RMSE': 'mean', 'wMAPE (%)': 'mean', 'n_predictions': 'first'})
    summary.columns = ['MAE_mean', 'MAE_std', 'RMSE_mean', 'wMAPE_mean', 'n_predictions']
    summary.reset_index().to_csv(output/'metrics_summary.csv', index=False)

    pairs = [('sales_transformer', 'full', 'last_value', 'full'),
             ('fusion_full_normal', 'full', 'sales_transformer', 'full')]
    for scenario in SCENARIOS:
        sales_scenario = scenario if scenario in SALES_SCENARIOS else 'full'
        for left in ('full_training', 'dropout_zero', 'dropout_zero_p03', 'dropout_learned'):
            pairs.append((left, scenario, 'sales_transformer', sales_scenario))
        pairs.append(('dropout_zero', scenario, 'full_training', scenario))
    pairs.pop(1)   # đã có trong vòng lặp (full_training - sales_transformer, full)
    comparisons = []
    for left, left_scenario, right, right_scenario in pairs:
        for seed in SEEDS:
            products, time_weights = _resample_weights(n_articles, n_origins, repetitions,
                                                       bootstrap_seed+seed)
            delta = (errors[(left, left_scenario, seed)]
                     - errors[(right, right_scenario, 0 if right == 'last_value' else seed)])
            for group, flag in groups.items():
                mask = np.repeat(flag.reshape(n_origins, n_articles, 1), 2, axis=2)
                mean, low, high = _bootstrap(delta, mask, products, time_weights)
                comparisons.append({'left': left, 'right': right, 'left_scenario': left_scenario,
                                    'right_scenario': right_scenario, 'group': group, 'seed': seed,
                                    'MAE_difference': mean, 'CI95_low': low, 'CI95_high': high})
    pd.DataFrame(comparisons).to_csv(output/'paired_by_seed.csv', index=False)
    pd.DataFrame(attention).to_csv(output/'attention_by_seed.csv', index=False)
    pd.DataFrame(attention).groupby(['group', 'scenario', 'model', 'measure'], sort=False)[
        ['cls', 'sales_12_tokens', 'image', 'text']].agg(['mean', 'std']).to_csv(
        output/'attention_summary.csv')
    pd.DataFrame(checks).to_csv(output/'reproduction_checks.csv', index=False)
    manifest.update(status='complete', elapsed_seconds=time.perf_counter()-started,
                    reproduction_checks=len(checks),
                    max_reproduction_gap=max(abs(c['new_MAE']-c['saved_MAE']) for c in checks))
    write_json(output/'run_config.json', manifest)
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--processed-data-dir', default='processed_data/v2')
    parser.add_argument('--embeddings-dir', default='embeddings/v2')
    parser.add_argument('--stage4-dir', default='results/stage4-v21-original/20261023T021716Z_fe0e889f')
    parser.add_argument('--stage5-dir', default='results/stage5-v33/extracted/full')
    parser.add_argument('--stage5-p03-dir', default='results/stage5-v35/extracted/training')
    parser.add_argument('--reference-dir', default='results/stage5-v35/extracted/reanalysis')
    parser.add_argument('--output-dir', default='results/missing_gaps_v1')
    run(**vars(parser.parse_args()))
