"""Package saved Stage 5 prediction rows for CPU paired analysis on Kaggle."""
import hashlib
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'results/stage5-v35/extracted/reanalysis'
DEST = ROOT/'artifacts/kaggle/stage5-v35-predictions-upload'
ARCHIVE = DEST/'stage5-v35-predictions.bin'
SCENARIOS = ('full', 'missing_image', 'missing_text', 'missing_image_text',
             'partial_history')
MODELS = ('full_training', 'dropout_zero', 'dropout_zero_p03', 'dropout_learned')


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def package():
    config = json.loads((SOURCE/'run_config.json').read_text(encoding='utf-8'))
    if config.get('status') != 'complete' or len(config.get('source_runs', {})) != 4:
        raise ValueError('Require completed version 35 four-model reanalysis')
    files = [SOURCE/'run_config.json']
    files += [SOURCE/'predictions'/model/f'seed{seed}_{scenario}.csv.gz'
              for model in MODELS for seed in (42, 43, 44)
              for scenario in SCENARIOS]
    if any(not path.is_file() for path in files):
        raise FileNotFoundError('Stage 5 prediction archive is incomplete')
    DEST.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ARCHIVE, 'w', compression=zipfile.ZIP_STORED) as bundle:
        for path in files:
            bundle.write(path, (Path('reanalysis')/path.relative_to(SOURCE)).as_posix())
    with zipfile.ZipFile(ARCHIVE) as bundle:
        if bundle.testzip() is not None or len(bundle.namelist()) != len(files):
            raise ValueError('Stage 5 prediction archive failed CRC/count validation')
    manifest = {
        'schema_version': 1, 'status': 'complete_verified',
        'source': 'Kaggle DATN_Notebook version 35 saved reanalysis',
        'archive_sha256': sha256(ARCHIVE),
        'cohort_sha256': config['complete_article_ids_sha256'],
        'data_hashes': config['data_hashes'],
        'files': {(Path('reanalysis')/path.relative_to(SOURCE)).as_posix(): sha256(path)
                  for path in files},
    }
    (DEST/'input_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    (DEST/'dataset-metadata.json').write_text(json.dumps({
        'title': 'HM DATN Stage 5 Version 35 Predictions',
        'id': 'alexnguyen147/hm-datn-stage5-v35-predictions',
        'isPrivate': True,
        'licenses': [{'name': 'other'}],
        'subtitle': 'Saved test predictions for paired Stage 4 and Stage 5 analysis',
    }, indent=2), encoding='utf-8')
    return ARCHIVE


if __name__ == '__main__':
    print(package())
