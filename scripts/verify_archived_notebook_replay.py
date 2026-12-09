"""Execute only the historical result cells without training or extraction."""
from pathlib import Path
import contextlib
import io
import json
import os
import shutil
import sys
import zipfile

import nbformat
import pandas as pd
import torch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
ARCHIVE = ROOT/'artifacts/kaggle/stage5-source-upload-fixed/src.zip'
PREVIEW = ROOT/'artifacts/kaggle/archived-notebook-preview'
os.environ['MPLBACKEND'] = 'Agg'


def verify():
    PREVIEW.mkdir(parents=True, exist_ok=True)
    source_root = PREVIEW/'source'
    source_root.mkdir(exist_ok=True)
    with zipfile.ZipFile(ARCHIVE) as bundle:
        for name in bundle.namelist():
            if name.startswith('reference/'):
                bundle.extract(name, source_root)
    notebook = nbformat.read(ROOT/'integrations/kaggle/datn-notebook/datn-notebook.ipynb', as_version=4)
    nbformat.validate(notebook)
    working = PREVIEW/'working'
    working.mkdir(exist_ok=True)
    scope = {
        'CODE_ROOT': source_root,
        'DATA_DIR': ROOT/'processed_data/v2',
        'EMBEDDINGS_DIR': ROOT/'embeddings/v2',
        'RAW_DIR': ROOT/'raw_data',
        'WORK_ROOT': working,
        'OUTPUT_DIR': working/'results/stage5',
        'Path': Path,
        'json': json,
        'pd': pd,
        'torch': torch,
        'shutil': shutil,
        'RUN_STAGE3_TRAIN': False,
        'RUN_STAGE1_BUILD': False,
        'RUN_STAGE2_EXTRACTION': False,
        'RUN_STAGE4_SMOKE': False,
        'RUN_STAGE4_PILOT': False,
        'RUN_STAGE4_FULL': False,
    }
    import IPython.display
    seen = []
    original_display = IPython.display.display
    IPython.display.display = lambda *values, **kwargs: seen.extend(values)
    scope['display'] = IPython.display.display
    import matplotlib.pyplot as plt
    original_show = plt.show
    plt.show = lambda *args, **kwargs: seen.append(plt.gcf())
    ids = [
        'c756c329', 'ac14cb25', '49fcd8fd', 'dd20c7f0', '9074befb',
        'matched-stage3-table', '8c9e5f38', '4cece941', '1c1175cf',
        'a22dd9ca', '1caba6c3',
        '4f8fb282', 'ca7602c6', 'ec85a7b2', '763cd2f4', '08a99e2f',
        '282dfcfe', '791223e9', 'e1947b5d', '12af1cdd', 'a6eb380c',
        '3d67e7b5', '7933cf1d', '9b6b291a', 'ca836278', '67785cae',
        '69e7d98c', 'fdfad13b', '8ce81fdc', 'da5d1b55', '09cbe021',
        'b6861b46', '7a06718c', '22793bda', 'verified-summary-table',
        'paired-evidence-table', 'temporal-backtest-preflight',
    ]
    cells = {c.get('id'): c for c in notebook.cells if c.cell_type == 'code'}
    try:
        for cell_id in ids:
            before = len(seen)
            with contextlib.redirect_stdout(io.StringIO()) as output:
                exec(compile(cells[cell_id].source, cell_id, 'exec'), scope)
            if len(seen) == before and not output.getvalue().strip():
                raise AssertionError(f'Replay cell produced no visible result: {cell_id}')
            print(cell_id, 'displays', len(seen)-before, 'text_chars', len(output.getvalue()))
    finally:
        IPython.display.display = original_display
        plt.show = original_show
    assert scope['REPLAY_STAGE5'] and len(scope['run_dirs']) == 3
    assert len(scope['summary_v21']) == 6 and len(scope['validation_v21']) == 18
    assert len(scope['generated']) == 90 and scope['input_manifest']['status'] == 'complete_verified'
    assert len(scope['fold_rows']) == 3 and not scope['RUN_TEMPORAL_PILOT']
    return len(ids)


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    print('Verified archived result cells:', verify())
