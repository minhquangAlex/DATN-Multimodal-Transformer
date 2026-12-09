"""Package train-selected retrospective folds for a private Kaggle input."""
import hashlib
import json
from pathlib import Path
import shutil
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'results/temporal-backtest/inputs'
DEST = ROOT/'artifacts/kaggle/temporal-folds-upload'
ARCHIVE = DEST/'temporal-folds-v1.bin'


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def package():
    fold_manifest = json.loads((SOURCE/'backtest_manifest.json').read_text(encoding='utf-8'))
    if fold_manifest.get('status') != 'stage1_complete' or len(fold_manifest['folds']) != 3:
        raise ValueError('Require three prepared train-only folds')
    files = [SOURCE/'backtest_manifest.json', SOURCE/'union_selected_articles.csv']
    for fold in fold_manifest['folds']:
        files += [SOURCE/fold/name for name in
                  ('selected_articles.csv', 'dataset_index.csv', 'stage1_summary.json')]
    for path in files:
        if not path.is_file():
            raise FileNotFoundError(path)
    DEST.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ARCHIVE, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=4) as bundle:
        for path in files:
            bundle.write(path, path.relative_to(SOURCE).as_posix())
    with zipfile.ZipFile(ARCHIVE) as bundle:
        if bundle.testzip() is not None or len(bundle.namelist()) != len(files):
            raise ValueError('Fold archive failed CRC/count validation')
    manifest = {
        'schema_version': 1, 'status': 'complete_verified',
        'archive_sha256': sha256(ARCHIVE),
        'fold_manifest_sha256': sha256(SOURCE/'backtest_manifest.json'),
        'files': {path.relative_to(SOURCE).as_posix(): sha256(path) for path in files},
        'evaluation_scope': 'retrospective_temporal_backtest',
        'independent_final_holdout': False,
    }
    (DEST/'input_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    shutil.copy2(SOURCE/'backtest_manifest.json', DEST/'backtest_manifest.json')
    (DEST/'dataset-metadata.json').write_text(json.dumps({
        'title': 'HM DATN Retrospective Temporal Folds V1',
        'id': 'alexnguyen147/hm-datn-temporal-folds-v1',
        'isPrivate': True,
        'licenses': [{'name': 'other'}],
        'subtitle': 'Three train-selected historical folds for retail forecasting',
    }, indent=2), encoding='utf-8')
    return ARCHIVE


if __name__ == '__main__':
    print(package())
