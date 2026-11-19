"""Local/Kaggle resolution rules that must neither guess nor silently pick a dataset."""
import json

import pytest

from src.utils import paths


def _stage1_folder(folder, schema_version=2):
    folder.mkdir(parents=True)
    (folder/'stage1_summary.json').write_text(json.dumps({'schema_version': schema_version}), encoding='utf-8')
    (folder/'dataset_index.csv').touch()
    (folder/'selected_articles.csv').touch()
    return folder


def _embedding_folder(folder):
    (folder/'image').mkdir(parents=True)
    (folder/'text').mkdir()
    (folder/'image/image_embeddings.pt').touch()
    (folder/'text/text_embeddings.pt').touch()
    (folder/'metadata.json').write_text(json.dumps({'schema_version': 2, 'image_model': 'clip'}), encoding='utf-8')
    return folder


def test_explicit_override_is_returned_without_lookup(tmp_path):
    assert paths.resolve_data_dir(tmp_path, override='custom/data') == paths.Path('custom/data')
    assert paths.resolve_embeddings_dir(tmp_path, override='custom/emb') == paths.Path('custom/emb')
    assert paths.resolve_raw_dir(tmp_path, override='custom/raw') == paths.Path('custom/raw')


def test_local_layout_is_preferred_outside_kaggle(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, 'KAGGLE_INPUT_ROOT', tmp_path/'missing-input')
    local = _stage1_folder(tmp_path/'processed_data/v2')
    emb = _embedding_folder(tmp_path/'embeddings/v2')
    assert paths.resolve_data_dir(tmp_path) == local
    assert paths.resolve_embeddings_dir(tmp_path) == emb
    assert paths.resolve_raw_dir(tmp_path) == tmp_path/'raw_data'


def test_two_matching_kaggle_datasets_are_rejected(tmp_path, monkeypatch):
    kaggle = tmp_path/'input'
    _stage1_folder(kaggle/'first')
    _stage1_folder(kaggle/'second')
    monkeypatch.setattr(paths, 'KAGGLE_INPUT_ROOT', kaggle)
    with pytest.raises(ValueError, match='expected exactly one'):
        paths.resolve_data_dir(tmp_path/'code')


def test_kaggle_dataset_with_old_schema_is_not_selected(tmp_path, monkeypatch):
    kaggle = tmp_path/'input'
    _stage1_folder(kaggle/'old', schema_version=1)
    current = _stage1_folder(kaggle/'current')
    monkeypatch.setattr(paths, 'KAGGLE_INPUT_ROOT', kaggle)
    assert paths.resolve_data_dir(tmp_path/'code') == current.resolve()


def test_raw_dir_requires_transactions_next_to_articles(tmp_path, monkeypatch):
    kaggle = tmp_path/'input'
    complete = kaggle/'hm'
    incomplete = kaggle/'other'
    for folder in (complete, incomplete):
        folder.mkdir(parents=True)
        (folder/'articles.csv').touch()
    (complete/'transactions_train.csv').touch()
    monkeypatch.setattr(paths, 'KAGGLE_INPUT_ROOT', kaggle)
    assert paths.resolve_raw_dir(tmp_path/'code') == complete.resolve()


def test_search_skips_image_folders(tmp_path):
    (tmp_path/'images').mkdir()
    (tmp_path/'images/metadata.json').touch()
    (tmp_path/'real').mkdir()
    (tmp_path/'real/metadata.json').touch()
    found = paths.find_named_files(tmp_path, 'metadata.json')
    assert [path.parent.name for path in found] == ['real']


def test_embedding_resolution_rejects_ambiguous_payloads(tmp_path, monkeypatch):
    kaggle = tmp_path/'input'
    _embedding_folder(kaggle/'a')
    _embedding_folder(kaggle/'b')
    monkeypatch.setattr(paths, 'KAGGLE_INPUT_ROOT', kaggle)
    with pytest.raises(ValueError, match='Stage 2'):
        paths.resolve_embeddings_dir(tmp_path/'code')
