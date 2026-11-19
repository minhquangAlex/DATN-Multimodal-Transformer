"""Cold-start Transformers: does a multimodal model help, and is it robust when modalities are absent?

Trained on training articles of the embedding sample, selected on validation MAE (log1p scale).
The test cohort is never read. Metadata, image and text are three optional token channels.
"""
import argparse
import platform
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from src.config import file_sha256, write_json
from src.data.cold_start import ColdStartConfig
from src.models.cold_start_transformer import ColdStartTransformer
from src.pipeline.run_cold_start_baselines import prepare_cold_start
from src.pipeline.run_cold_start_embedding_baselines import embedding_arrays
from src.utils.reproducibility import seed_everything

VARIANTS = {
    'sales_only': dict(meta=False, image=False, text=False, dropout=0.0),
    'sales_meta': dict(meta=True, image=False, text=False, dropout=0.0),
    'sales_meta_dropout': dict(meta=True, image=False, text=False, dropout=0.2),
    'sales_img_txt': dict(meta=False, image=True, text=True, dropout=0.0),
    'sales_img_txt_dropout': dict(meta=False, image=True, text=True, dropout=0.2),
    'sales_meta_img_txt': dict(meta=True, image=True, text=True, dropout=0.0),
    'sales_meta_img_txt_dropout': dict(meta=True, image=True, text=True, dropout=0.2),
    # independent dropout plus a joint drop of every static channel with probability `group`
    'sales_meta_img_txt_gdrop10': dict(meta=True, image=True, text=True, dropout=0.2, group=0.1),
    'sales_meta_img_txt_gdrop20': dict(meta=True, image=True, text=True, dropout=0.2, group=0.2),
    'sales_meta_img_txt_gdrop30': dict(meta=True, image=True, text=True, dropout=0.2, group=0.3),
}
SCENARIOS = {'full': (), 'no_meta': ('meta',), 'no_image_text': ('image', 'text'),
             'no_static': ('meta', 'image', 'text'), 'no_image': ('image',), 'no_text': ('text',)}
HYPERPARAMETERS = dict(d_model=64, nhead=4, num_layers=2, dim_feedforward=128, dropout=0.1, learning_rate=1e-3,
                       batch_size=256, epochs=40, patience=6, grad_clip=1.0)


def load_embedding_sources(sources):
    """Concatenate verified embedding bundles; article IDs must be unique across bundles."""
    parts = [embedding_arrays(selected_csv, embeddings_dir) for selected_csv, embeddings_dir in sources]
    ids = [key for part in parts for key in part[0]]
    if len(set(ids)) != len(ids):
        raise ValueError('Embedding bundles overlap')
    matrices = {name: np.concatenate([part[1][name] for part in parts]) for name in ('image', 'text')}
    available = {name: np.concatenate([part[2][name] for part in parts]) for name in ('image', 'text')}
    return ids, matrices, available


def build_data(weekly_dir, articles_csv, selected_csv, embeddings_dir, config=None, extra_sources=(),
               splits=('train', 'val')):
    config = config or ColdStartConfig()
    base = prepare_cold_start(weekly_dir, articles_csv, config)
    ids, matrices, available = load_embedding_sources([(selected_csv, embeddings_dir), *extra_sources])
    position = {key: i for i, key in enumerate(ids)}
    art = base.meta.article_id.map(position)
    keep = (art.notna() & base.meta.split.isin(list(splits))).to_numpy()
    meta = base.meta[keep].reset_index(drop=True)
    features = base.features[keep]
    split = meta.split.to_numpy()
    return {
        'meta': meta, 'article': art[keep].to_numpy(dtype=int),
        'history': np.log1p(base.history[keep]).astype(np.float32), 'observed': base.observed[keep],
        'context': np.column_stack([features[:, 0] / 12.0, features[:, 7], features[:, 8]]).astype(np.float32),
        'codes': base.codes[keep], 'target': base.target[keep].astype(np.float32),
        'image': matrices['image'], 'text': matrices['text'],
        'image_available': available['image'], 'text_available': available['text'],
        'train': split == 'train', 'val': split == 'val', 'test': split == 'test', 'ages': meta.age.to_numpy(),
        'base': base, 'keep': keep,
        'cardinalities': [int(base.codes[:, i].max()) + 1 for i in range(base.codes.shape[1])]}


class Tensors:
    """All arrays on the training device; batches are gathered by index."""

    def __init__(self, data, device):
        self.device = device
        as_tensor = lambda a, dtype=None: torch.as_tensor(a, device=device, dtype=dtype)
        self.history, self.observed = as_tensor(data['history']), as_tensor(data['observed'])
        self.context, self.codes = as_tensor(data['context']), as_tensor(data['codes'], torch.long)
        self.target = as_tensor(data['target'])
        self.article = as_tensor(data['article'], torch.long)
        self.image, self.text = as_tensor(data['image']), as_tensor(data['text'])
        self.image_available = as_tensor(data['image_available'])
        self.text_available = as_tensor(data['text_available'])

    def batch(self, index, absent=(), drop=None, group=0.0, generator=None):
        article = self.article[index]
        size = len(index)
        present = {'meta': torch.ones(size, dtype=torch.bool, device=self.device),
                   'image': self.image_available[article], 'text': self.text_available[article]}
        for name in absent:
            present[name] = torch.zeros(size, dtype=torch.bool, device=self.device)
        if drop:
            for name in ('meta', 'image', 'text'):
                present[name] = present[name] & ~(torch.rand(size, device=self.device, generator=generator) < drop)
        if group:
            joint = torch.rand(size, device=self.device, generator=generator) < group
            for name in ('meta', 'image', 'text'):
                present[name] = present[name] & ~joint
        return dict(history=self.history[index].unsqueeze(-1), observed=self.observed[index],
                    context=self.context[index], image=self.image[article], text=self.text[article],
                    meta=self.codes[index], present=present)


def make_model(name, data, h):
    spec = VARIANTS[name]
    return ColdStartTransformer(spec['meta'], spec['image'], spec['text'], data['cardinalities'],
                                image_dim=data['image'].shape[1], text_dim=data['text'].shape[1],
                                d_model=h['d_model'], nhead=h['nhead'], num_layers=h['num_layers'],
                                dim_feedforward=h['dim_feedforward'], dropout=h['dropout'])


@torch.no_grad()
def predict(model, tensors, index, absent=(), batch_size=2048):
    model.eval()
    outputs = []
    for start in range(0, len(index), batch_size):
        chunk = index[start:start + batch_size]
        outputs.append(torch.expm1(model(**tensors.batch(chunk, absent))).clamp_min(0))
    return torch.cat(outputs).cpu().numpy()


def log_mae(pred, target):
    return float(np.abs(np.log1p(pred) - np.log1p(target)).mean())


def train_variant(data, tensors, name, seed, output, device, h):
    spec = VARIANTS[name]
    seed_everything(seed)
    model = make_model(name, data, h).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=h['learning_rate'])
    train_index = torch.as_tensor(np.flatnonzero(data['train']), device=device)
    val_index = torch.as_tensor(np.flatnonzero(data['val']), device=device)
    val_target = data['target'][data['val']]
    generator = torch.Generator(device=device).manual_seed(seed)
    best, best_state, stale, history = float('inf'), None, 0, []
    for epoch in range(1, h['epochs'] + 1):
        model.train()
        order = train_index[torch.randperm(len(train_index), device=device, generator=generator)]
        total = 0.0
        for start in range(0, len(order), h['batch_size']):
            index = order[start:start + h['batch_size']]
            prediction = model(**tensors.batch(index, drop=spec['dropout'], group=spec.get('group', 0.0), generator=generator))
            loss = torch.nn.functional.mse_loss(prediction, torch.log1p(tensors.target[index]))
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), h['grad_clip'])
            optimizer.step()
            total += float(loss.detach()) * len(index)
        val = log_mae(predict(model, tensors, val_index), val_target)
        history.append({'epoch': epoch, 'train_loss': total / len(order), 'val_MAE_log1p': val})
        if val < best:
            best, stale = val, 0
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        else:
            stale += 1
            if stale >= h['patience']:
                break
    model.load_state_dict(best_state)
    pd.DataFrame(history).to_csv(output / 'histories' / f'{name}_seed{seed}.csv', index=False)
    torch.save(best_state, output / 'checkpoints' / f'{name}_seed{seed}.pt')
    used = [m for m in ('meta', 'image', 'text') if spec[m]]
    rows, predictions = [], {}
    for scenario, absent in SCENARIOS.items():
        effective = tuple(m for m in absent if m in used)
        if scenario != 'full' and not effective:
            continue  # the scenario removes nothing this variant uses
        pred = predict(model, tensors, val_index, effective)
        predictions[scenario] = pred
        for age in [None] + sorted(set(data['ages'][data['val']].tolist())):
            mask = np.ones(len(pred), dtype=bool) if age is None else data['ages'][data['val']] == age
            error = pred[mask] - val_target[mask]
            rows.append({'variant': name, 'seed': seed, 'scenario': scenario, 'age': 'all' if age is None else int(age),
                         'n': int(error.size), 'MAE': float(np.abs(error).mean()),
                         'MAE_log1p': log_mae(pred[mask], val_target[mask]),
                         'RMSE': float(np.sqrt((error ** 2).mean())), 'bias': float(error.mean()),
                         'best_epoch': int(np.argmin([r['val_MAE_log1p'] for r in history]) + 1),
                         'epochs_run': len(history)})
    np.savez_compressed(output / 'predictions' / f'{name}_seed{seed}.npz', **predictions)
    return rows, sum(p.numel() for p in model.parameters())


def run_train_cold_start(weekly_dir, articles_csv, selected_csv, embeddings_dir, output_dir,
                         variants=tuple(VARIANTS), seeds=(42, 43, 44, 45, 46), device=None, hyperparameters=None,
                         extra_sources=()):
    started = time.time()
    settings = {**HYPERPARAMETERS, **(hyperparameters or {})}
    device = torch.device(device or ('cuda' if torch.cuda.is_available() else 'cpu'))
    output = Path(output_dir)
    for folder in ('histories', 'checkpoints', 'predictions'):
        (output / folder).mkdir(parents=True, exist_ok=True)
    data = build_data(weekly_dir, articles_csv, selected_csv, embeddings_dir, extra_sources=extra_sources)
    tensors = Tensors(data, device)
    val = data['val']
    np.savez_compressed(output / 'val_index.npz', target=data['target'][val], age=data['ages'][val],
                        article=data['article'][val])
    rows, parameters = [], {}
    for name in variants:
        for seed in seeds:
            run_rows, parameters[name] = train_variant(data, tensors, name, seed, output, device, settings)
            rows.extend(run_rows)
            overall = [r for r in run_rows if r['scenario'] == 'full' and r['age'] == 'all'][0]
            print(f'{name} seed {seed}: val MAE_log1p {overall["MAE_log1p"]:.4f} MAE {overall["MAE"]:.2f} '
                  f'best epoch {overall["best_epoch"]} ({time.time() - started:.0f}s)', flush=True)
            pd.DataFrame(rows).to_csv(output / 'transformer_results.csv', index=False)
    write_json(output / 'run_config.json', {
        'status': 'complete', 'stage': 'cold_start_transformer', 'evaluated_splits': ['val'], 'test_evaluated': False,
        'variants': {k: VARIANTS[k] for k in variants}, 'seeds': list(seeds), 'hyperparameters': settings,
        'parameters': parameters, 'train_samples': int(data['train'].sum()), 'val_samples': int(data['val'].sum()),
        'train_articles': int(len(set(data['meta'].article_id[data['train']]))),
        'selection': 'validation MAE on log1p scale; early stopping on the same metric',
        'device': str(device), 'torch': torch.__version__, 'python': platform.python_version(),
        'selected_articles_sha256': file_sha256(selected_csv), 'elapsed_seconds': time.time() - started})
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--weekly-dir', default='processed_data/v2')
    parser.add_argument('--articles-csv', default='raw_data/articles.csv')
    parser.add_argument('--selected-csv', required=True)
    parser.add_argument('--embeddings-dir', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--variants', nargs='+', choices=list(VARIANTS), default=list(VARIANTS))
    parser.add_argument('--seeds', nargs='+', type=int, default=[42, 43, 44, 45, 46])
    args = parser.parse_args()
    print(run_train_cold_start(args.weekly_dir, args.articles_csv, args.selected_csv, args.embeddings_dir,
                               args.output_dir, tuple(args.variants), tuple(args.seeds)))


if __name__ == '__main__':
    main()
