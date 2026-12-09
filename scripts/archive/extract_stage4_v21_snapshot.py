"""Extract displayed Stage 4 tables and figures from a user supplied Kaggle v21 notebook.

This preserves a rendered notebook snapshot. It does not reconstruct the
original checkpoint, per-seed test CSV, or run configuration.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
from pathlib import Path

import nbformat
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT/'results/notebook-snapshots/stage4-v21'


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(notebook_path: Path, output_dir: Path = DESTINATION) -> Path:
    notebook_path = Path(notebook_path)
    notebook = nbformat.read(notebook_path, as_version=4)
    source_cell = next(c for c in notebook.cells if c.cell_type == 'code'
                       and "display(pd.read_csv(STAGE4_DIR/'seed_summary.csv'))" in c.source)
    figure_cell = next(c for c in notebook.cells if c.cell_type == 'code'
                       and "FIGURE_DIR = RUN_DIR/'figures'" in c.source)
    tables = [pd.read_html(io.StringIO(o.data['text/html']))[0].drop(columns=['Unnamed: 0'], errors='ignore')
              for o in source_cell.outputs if o.output_type == 'display_data'
              and 'text/html' in o.get('data', {})]
    if len(tables) != 2:
        raise ValueError(f'Expected summary and validation tables; found {len(tables)}')
    summary, validation = tables
    expected_models = {'sales_transformer', 'multimodal_mlp', 'fusion_sales',
                       'fusion_sales_image', 'fusion_sales_text', 'fusion_full'}
    if set(summary.Model) != expected_models or len(summary) != 6 or not summary.MAE_count.eq(3).all():
        raise ValueError('Version 21 summary does not contain six three-seed models')
    if len(validation) != 18 or {(m, int(s)) for m, s in zip(validation.Model, validation.seed)} != {
            (model, seed) for model in expected_models for seed in (42, 43, 44)}:
        raise ValueError('Version 21 validation table is incomplete')
    figures = [o.data['image/png'] for o in figure_cell.outputs
               if o.output_type == 'display_data' and 'image/png' in o.get('data', {})]
    if len(figures) != 3:
        raise ValueError(f'Expected three Stage 4 figures; found {len(figures)}')
    output_dir.mkdir(parents=True, exist_ok=True)
    files = []
    for name, frame in [('displayed_seed_summary.csv', summary),
                        ('displayed_validation_results.csv', validation)]:
        path = output_dir/name
        frame.to_csv(path, index=False)
        files.append(path)
    for name, encoded in zip(('learning_curves.png', 'test_metrics.png', 'horizon_mae.png'), figures):
        path = output_dir/name
        path.write_bytes(base64.b64decode(encoded))
        files.append(path)
    manifest = {
        'schema_version': 1,
        'status': 'rendered_notebook_snapshot',
        'source': 'user supplied DATN_Notebook version 21',
        'source_notebook_sha256': digest(notebook_path),
        'observed_run_id': '20261023T021716Z_fe0e889f',
        'models': sorted(expected_models),
        'seeds': [42, 43, 44],
        'limits': [
            'Metrics have the precision displayed in the notebook HTML table.',
            'Original run_config.json, per-seed test metrics, and model checkpoints are not present.',
            'PNG figures are preserved notebook output, not plots regenerated from training histories.',
        ],
        'files': {p.name: digest(p) for p in files},
    }
    manifest_path = output_dir/'snapshot_manifest.json'
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    return manifest_path


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('notebook', type=Path)
    parser.add_argument('--output-dir', type=Path, default=DESTINATION)
    args = parser.parse_args()
    print(extract(args.notebook, args.output_dir))
