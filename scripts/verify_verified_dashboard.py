"""Execute the read-only Kaggle result cells against the packaged source."""
from pathlib import Path
import os
import sys
import zipfile

import nbformat


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT/'artifacts/kaggle/stage5-source-upload-fixed/src.zip'
PREVIEW = ROOT/'artifacts/kaggle/verified-dashboard-preview'
os.environ['MPLBACKEND'] = 'Agg'


def verify():
    PREVIEW.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ARCHIVE) as bundle:
        for name in bundle.namelist():
            if name.startswith('reference/verified/'):
                bundle.extract(name, PREVIEW)
    notebook = nbformat.read(ROOT/'integrations/kaggle/datn-notebook/datn-notebook.ipynb', as_version=4)
    scope = {'CODE_ROOT': PREVIEW}
    for cell_id in ('matched-stage3-table', 'verified-summary-table'):
        cell = next(cell for cell in notebook.cells if cell.get('id') == cell_id)
        exec(compile(cell.source, cell_id, 'exec'), scope)
    return scope['comparison']


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    print(verify()[['Mô hình', 'MAE']])
