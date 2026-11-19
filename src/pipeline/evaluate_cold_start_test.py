"""Evaluate frozen cold-start checkpoints on one split (default: the untouched test cohort).

Nothing is trained or tuned here. Test evaluation refuses to run twice into the same output
directory (a marker file records the first read); validation can be used as a dry run.
Baselines (last value and GBM on history and metadata) are fitted on the training cohort and
scored on exactly the same rows as the Transformers.
"""
import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from src.config import file_sha256, write_json
from src.pipeline.analyze_cold_start_transformer import analyze_cold_start_transformer
from src.pipeline.run_cold_start_baselines import fit_predict_gbm
from src.pipeline.train_cold_start import (HYPERPARAMETERS, SCENARIOS, VARIANTS, Tensors, build_data, log_mae,
                                           make_model, predict)

# Pre-registered comparisons; FINAL is replaced by the selected group-dropout variant.
PREREGISTERED = (
    ('sales_meta', 'sales_only', 'full'),
    ('FINAL', 'sales_only', 'full'),
    ('FINAL', 'sales_meta', 'full'),
    ('FINAL', 'sales_meta_img_txt', 'full'),
    ('FINAL', 'sales_only', 'no_meta'),
    ('FINAL', 'sales_meta_dropout', 'no_meta'),
    ('FINAL', 'sales_only', 'no_static'),
    ('FINAL', 'gbm_hm', 'full'),
    ('FINAL', 'last_value', 'full'),
    ('sales_img_txt_dropout', 'sales_only', 'full'),
)


def _checkpoint_fingerprint(directory, names):
    digest = hashlib.sha256()
    for path in sorted(Path(directory).glob('*.pt')):
        if path.name.split('_seed')[0] in names:
            digest.update(path.name.encode() + file_sha256(path).encode())
    return digest.hexdigest()


def _rows(name, seed, scenario, pred, target, ages):
    rows = []
    for age in [None] + sorted(set(ages.tolist())):
        mask = np.ones(len(pred), dtype=bool) if age is None else ages == age
        error = pred[mask] - target[mask]
        rows.append({'variant': name, 'seed': seed, 'scenario': scenario, 'age': 'all' if age is None else int(age),
                     'n': int(error.size), 'MAE': float(np.abs(error).mean()),
                     'MAE_log1p': log_mae(pred[mask], target[mask]), 'RMSE': float(np.sqrt((error ** 2).mean())),
                     'bias': float(error.mean()), 'best_epoch': 0, 'epochs_run': 0})
    return rows


def evaluate_cold_start_split(split, weekly_dir, articles_csv, selected_csv, embeddings_dir, checkpoints_dir,
                              output_dir, variants, seeds, final_variant, extra_sources=(), settings=None,
                              device=None, allow_repeat=False):
    started = time.time()
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    marker = output / f'{split}_evaluation_marker.json'
    if split == 'test' and marker.exists() and not allow_repeat:
        raise RuntimeError(f'The test cohort was already evaluated ({marker}); refusing to read it again.')
    settings = {**HYPERPARAMETERS, **(settings or {})}
    device = torch.device(device or ('cuda' if torch.cuda.is_available() else 'cpu'))
    data = build_data(weekly_dir, articles_csv, selected_csv, embeddings_dir, extra_sources=extra_sources,
                      splits=('train', split))
    if split == 'test':
        marker.write_text(json.dumps({
            'split': 'test', 'variants': list(variants), 'seeds': list(seeds), 'final_variant': final_variant,
            'checkpoint_fingerprint': _checkpoint_fingerprint(Path(checkpoints_dir), set(variants)),
            'read_at_unix': time.time()}, indent=2), encoding='utf-8')
    tensors = Tensors(data, device)
    rows_mask = data[split]
    index = torch.as_tensor(np.flatnonzero(rows_mask), device=device)
    target, ages, article = data['target'][rows_mask], data['ages'][rows_mask], data['article'][rows_mask]
    np.savez_compressed(output / f'{split}_index.npz', target=target, age=ages, article=article)
    (output / 'predictions').mkdir(exist_ok=True)

    rows = []
    for name in variants:
        spec = VARIANTS[name]
        used = [m for m in ('meta', 'image', 'text') if spec[m]]
        for seed in seeds:
            model = make_model(name, data, settings).to(device)
            model.load_state_dict(torch.load(Path(checkpoints_dir) / f'{name}_seed{seed}.pt', map_location=device,
                                             weights_only=True))
            predictions = {}
            for scenario, absent in SCENARIOS.items():
                effective = tuple(m for m in absent if m in used)
                if scenario != 'full' and not effective:
                    continue
                predictions[scenario] = predict(model, tensors, index, effective)
                rows.extend(_rows(name, seed, scenario, predictions[scenario], target, ages))
            np.savez_compressed(output / 'predictions' / f'{name}_seed{seed}.npz', **predictions)
            print(f'{split} {name} seed {seed} done ({time.time() - started:.0f}s)', flush=True)

    # Baselines fitted on every training sample of the cohort, scored on the same rows.
    base = data['base']
    train_all = (base.meta.split == 'train').to_numpy()
    sets, categorical = _baseline_sets(base)
    keep = data['keep']
    evaluated = np.flatnonzero(keep)[rows_mask]
    gbm = fit_predict_gbm('gbm_history_metadata', {k: v[train_all] for k, v in sets.items()},
                          base.target[train_all], {k: v[evaluated] for k, v in sets.items()}, categorical, 42)
    last = np.repeat(base.history[evaluated][:, -1:], base.target.shape[1], axis=1).astype(np.float64)
    for name, pred in (('gbm_hm', gbm), ('last_value', last)):
        for seed in seeds:
            rows.extend(_rows(name, seed, 'full', pred, target, ages))
            np.savez_compressed(output / 'predictions' / f'{name}_seed{seed}.npz', full=pred)
    pd.DataFrame(rows).to_csv(output / 'transformer_results.csv', index=False)

    comparisons = tuple((final_variant if a == 'FINAL' else a, final_variant if b == 'FINAL' else b, s)
                        for a, b, s in PREREGISTERED)
    comparisons = tuple(c for c in comparisons if c[0] in set(variants) | {'gbm_hm', 'last_value'}
                        and c[1] in set(variants) | {'gbm_hm', 'last_value'})
    summary, paired, degradation, _ = analyze_cold_start_transformer(
        output, comparisons=comparisons, name=f'{split}_paired_differences', index_file=f'{split}_index.npz')
    write_json(output / 'run_config.json', {
        'status': 'complete', 'stage': 'cold_start_frozen_evaluation', 'split': split,
        'test_evaluated': split == 'test', 'variants': list(variants), 'seeds': list(seeds),
        'final_variant': final_variant, 'samples': int(rows_mask.sum()), 'articles': int(len(set(article.tolist()))),
        'comparisons': [list(c) for c in comparisons], 'hyperparameters': settings,
        'elapsed_seconds': time.time() - started})
    return summary, paired


def _baseline_sets(base):
    features, codes = base.features, base.codes
    n_cat = codes.shape[1]
    sets = {'h': features, 'm': np.column_stack([features[:, [0, 7, 8]], codes]), 'hm': np.column_stack([features, codes])}
    categorical = {'h': None, 'm': [False] * 3 + [True] * n_cat, 'hm': [False] * features.shape[1] + [True] * n_cat}
    return sets, categorical


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--split', choices=['val', 'test'], default='val')
    parser.add_argument('--weekly-dir', default='processed_data/v2')
    parser.add_argument('--articles-csv', default='raw_data/articles.csv')
    parser.add_argument('--selected-csv', required=True)
    parser.add_argument('--embeddings-dir', required=True)
    parser.add_argument('--checkpoints-dir', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--variants', nargs='+', required=True)
    parser.add_argument('--seeds', nargs='+', type=int, default=[42, 43, 44, 45, 46])
    parser.add_argument('--final-variant', required=True)
    args = parser.parse_args()
    summary, paired = evaluate_cold_start_split(
        args.split, args.weekly_dir, args.articles_csv, args.selected_csv, args.embeddings_dir, args.checkpoints_dir,
        args.output_dir, tuple(args.variants), tuple(args.seeds), args.final_variant)
    print(summary.round(4).to_string())
    print(paired[paired.age_group == 'all'].round(4).to_string())


if __name__ == '__main__':
    main()
