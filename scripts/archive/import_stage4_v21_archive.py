"""Validate and import the original six-model Stage 4 Kaggle output archive."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import zipfile


ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT/'results/stage4-v21-original'
RUN_ID = '20261023T021716Z_fe0e889f'
MODELS = {'sales_transformer', 'multimodal_mlp', 'fusion_sales',
          'fusion_sales_image', 'fusion_sales_text', 'fusion_full'}
SEEDS = {42, 43, 44}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def rows_from_zip(bundle: zipfile.ZipFile, relative: str):
    return list(csv.DictReader(io.StringIO(bundle.read(f'{RUN_ID}/{relative}').decode('utf-8'))))


def import_archive(archive: Path, destination: Path = DESTINATION) -> Path:
    archive = Path(archive)
    with zipfile.ZipFile(archive) as bundle:
        if bundle.testzip() is not None:
            raise ValueError('Stage 4 archive CRC failed')
        members = [item for item in bundle.infolist() if not item.is_dir()]
        if not members or any(PurePosixPath(item.filename).parts[0] != RUN_ID or
                              '..' in PurePosixPath(item.filename).parts or
                              item.filename.startswith('/') or '\\' in item.filename
                              for item in members):
            raise ValueError('Unexpected or unsafe Stage 4 archive member')
        if any((item.external_attr >> 16) & 0o170000 == 0o120000 for item in members):
            raise ValueError('Stage 4 archive contains a symlink')
        if sum(item.file_size for item in members) > 200_000_000:
            raise ValueError('Stage 4 archive unexpectedly large')
        config = json.loads(bundle.read(f'{RUN_ID}/run_config.json'))
        if (config.get('status') != 'complete' or config.get('stage') != 4 or
                config.get('run_id') != RUN_ID or set(config.get('models', [])) != MODELS or
                set(config.get('seeds', [])) != SEEDS or config.get('seq_len') != 12 or
                config.get('pred_len') != 2 or config.get('target_transform') != 'log1p'):
            raise ValueError('Stage 4 run configuration does not match the original protocol')
        matched = json.loads((ROOT/'results/matched-baselines-7974/run_config.json').read_text(encoding='utf-8'))
        if (config['data_hashes'] != matched['data_hashes'] or
                config['embedding_metadata_sha256'] != matched['embedding_metadata_sha256'] or
                config['complete_article_ids_sha256'] != matched['complete_article_ids_sha256']):
            raise ValueError('Stage 4 archive uses different data or embeddings')
        results = rows_from_zip(bundle, 'model_results.csv')
        validation = rows_from_zip(bundle, 'validation_results.csv')
        expected = {(model, seed) for model in MODELS for seed in SEEDS}
        if ({(row['Model'], int(row['seed'])) for row in results} != expected or
                {(row['Model'], int(row['seed'])) for row in validation} != expected or
                len(results) != 18 or len(validation) != 18):
            raise ValueError('Stage 4 test or validation rows are incomplete')
        summary = rows_from_zip(bundle, 'seed_summary.csv')
        if len(summary) != 6 or {row['Model'] for row in summary} != MODELS or any(
                int(row['MAE_count']) != 3 for row in summary):
            raise ValueError('Stage 4 six-model summary is incomplete')
        names = {item.filename for item in members}
        for model, seed in expected:
            folder = f'{RUN_ID}/checkpoints/seed{seed}/'
            if not {folder+f'best_{model}.pt', folder+f'{model}_history.csv',
                    f'{RUN_ID}/predictions/{model}_seed{seed}.csv.gz'}.issubset(names):
                raise ValueError(f'Missing Stage 4 checkpoint/history/prediction: {model}, {seed}')
        snapshot = json.loads((ROOT/'results/notebook-snapshots/stage4-v21/snapshot_manifest.json').read_text(encoding='utf-8'))
        snapshot_rows = list(csv.DictReader((ROOT/'results/notebook-snapshots/stage4-v21/displayed_seed_summary.csv').open(encoding='utf-8', newline='')))
        displayed = {row['Model']: float(row['MAE_mean']) for row in snapshot_rows}
        if snapshot['observed_run_id'] != RUN_ID or any(
                abs(float(row['MAE_mean']) - displayed[row['Model']]) > 1e-5 for row in summary):
            raise ValueError('Original archive conflicts with the supplied version 21 notebook output')
        destination.mkdir(parents=True, exist_ok=True)
        for item in members:
            target = destination/item.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            with bundle.open(item) as source, target.open('wb') as output:
                while block := source.read(1024 * 1024):
                    output.write(block)
    run = destination/RUN_ID
    manifest = {
        'schema_version': 1,
        'status': 'complete_verified',
        'source': 'user supplied original Kaggle Stage 4 version 21 output archive',
        'archive_name': archive.name,
        'archive_sha256': sha256(archive),
        'run_id': RUN_ID,
        'source_notebook_sha256': snapshot['source_notebook_sha256'],
        'models': sorted(MODELS),
        'seeds': sorted(SEEDS),
        'cohort_sha256': config['complete_article_ids_sha256'],
        'files': {path.relative_to(run).as_posix(): sha256(path)
                  for path in sorted(run.rglob('*')) if path.is_file()},
    }
    path = destination/'archive_manifest.json'
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('archive', type=Path)
    parser.add_argument('--destination', type=Path, default=DESTINATION)
    args = parser.parse_args()
    print(import_archive(args.archive, args.destination))
