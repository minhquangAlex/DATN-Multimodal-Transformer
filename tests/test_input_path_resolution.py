"""Reference metadata in the source dataset must not masquerade as input data."""
import json

from src.utils import paths


def test_resolvers_ignore_reference_metadata_without_payload(tmp_path, monkeypatch):
    kaggle_input = tmp_path/'input'
    reference = kaggle_input/'source/reference/verified/input_metadata'
    stage1 = kaggle_input/'stage1'
    stage2 = kaggle_input/'embeddings'
    for folder in (reference, stage1, stage2/'image', stage2/'text'):
        folder.mkdir(parents=True)
    for folder in (reference, stage1):
        (folder/'stage1_summary.json').write_text(json.dumps({'schema_version': 2}), encoding='utf-8')
    for name in ('dataset_index.csv', 'selected_articles.csv'):
        (stage1/name).touch()
    for folder in (reference, stage2):
        (folder/'metadata.json').write_text(json.dumps({'schema_version': 2, 'image_model': 'clip'}), encoding='utf-8')
    (stage2/'image/image_embeddings.pt').touch()
    (stage2/'text/text_embeddings.pt').touch()
    monkeypatch.setattr(paths, 'KAGGLE_INPUT_ROOT', kaggle_input)

    assert paths.resolve_data_dir(tmp_path) == stage1.resolve()
    assert paths.resolve_embeddings_dir(tmp_path) == stage2.resolve()
