"""Build the minimal source archive needed for Kaggle Stage 4."""
from pathlib import Path
import hashlib
import json
import zipfile


ROOT = Path(__file__).resolve().parents[1]
FILES = (
    'notebooks/04_multimodal_transformer.ipynb',
    'requirements.txt',
    'requirements-figures.txt',
    'src/config.py',
    'src/data/dataset.py',
    'src/data/splits.py',
    'src/features/verify_embeddings.py',
    'src/models/baselines.py',
    'src/models/multimodal_transformer.py',
    'src/models/sales_transformer.py',
    'src/pipeline/train_stage4.py',
    'src/utils/metrics.py',
    'src/utils/paths.py',
    'src/utils/reproducibility.py',
    'src/utils/trainer.py',
)


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def build_archive(output_dir=None):
    output = Path(output_dir) if output_dir is not None else ROOT/'artifacts/kaggle'
    output.mkdir(parents=True, exist_ok=True)
    archive = output/'source-stage4.zip'
    for relative in FILES:
        if not (ROOT/relative).is_file():
            raise FileNotFoundError(ROOT/relative)
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as bundle:
        for relative in FILES:
            bundle.write(ROOT/relative, arcname=relative)
    with zipfile.ZipFile(archive) as bundle:
        if set(bundle.namelist()) != set(FILES) or bundle.testzip() is not None:
            raise ValueError('Stage 4 source archive failed integrity validation')
    manifest = {
        'archive': archive.name,
        'archive_sha256': sha256(archive),
        'files': {relative: sha256(ROOT/relative) for relative in FILES},
        'purpose': 'Stage 4 source and notebook; attach with Stage 1 v2 and embedding v2 inputs',
    }
    (output/'stage4-source-manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    return archive


if __name__ == '__main__':
    print(build_archive())
