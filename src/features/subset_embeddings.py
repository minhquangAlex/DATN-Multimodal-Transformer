"""Create provenance-matched per-fold embeddings from one union extraction."""
import json
from pathlib import Path

import pandas as pd
import torch

from src.config import file_sha256, write_json
from src.features.verify_embeddings import load_embedding_bundle, verify_stage2_embeddings


def subset_embedding_bundle(union_selected_path, union_embedding_dir,
                            fold_selected_path, output_dir):
    union_selected = Path(union_selected_path)
    source = Path(union_embedding_dir)
    fold_selected = Path(fold_selected_path)
    output = Path(output_dir)
    union_meta = json.loads((source/'metadata.json').read_text(encoding='utf-8'))
    if union_meta.get('validation') != 'passed':
        raise ValueError('Union embeddings must pass verification before subsetting')
    image, text, availability, _ = load_embedding_bundle(
        union_selected, source/'image/image_embeddings.pt',
        source/'text/text_embeddings.pt', source/'metadata.json', require_full=False)
    selected = pd.read_csv(fold_selected, dtype={'article_id': str})
    keys = selected.article_id.tolist()
    if not keys or len(keys) != len(set(keys)) or set(keys) - set(image):
        raise ValueError('Fold selected articles are not a unique subset of the union')
    output.mkdir(parents=True, exist_ok=True)
    image_path = output/'image/image_embeddings.pt'
    text_path = output/'text/text_embeddings.pt'
    image_path.parent.mkdir(parents=True, exist_ok=True)
    text_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({key: image[key] for key in keys}, image_path)
    torch.save({key: text[key] for key in keys}, text_path)
    availability_path = output/'availability.csv'
    availability.loc[keys].reset_index().to_csv(availability_path, index=False)
    metadata = dict(union_meta)
    metadata.update(
        validation='pending', article_count=len(keys),
        selected_articles_sha256=file_sha256(fold_selected),
        image_sha256=file_sha256(image_path), text_sha256=file_sha256(text_path),
        availability_sha256=file_sha256(availability_path),
        union_selected_articles_sha256=file_sha256(union_selected),
        union_embedding_metadata_sha256=file_sha256(source/'metadata.json'),
        subset_policy='exact fold article IDs from one pinned union extraction',
    )
    write_json(output/'metadata.json', metadata)
    verify_stage2_embeddings(fold_selected, image_path, text_path,
                             output/'metadata.json', require_full=False)
    return output
