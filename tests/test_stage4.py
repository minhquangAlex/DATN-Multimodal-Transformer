import json

import pandas as pd
import pytest
import torch

from src.config import file_sha256, write_json
from src.data.dataset import HMDataModule
from src.models.multimodal_transformer import MultimodalSalesTransformer
from src.pipeline.train_stage4 import run_stage4


def test_fusion_token_configurations_and_gradients():
    for config in MultimodalSalesTransformer.MODALITIES:
        model = MultimodalSalesTransformer(seq_len=3, pred_len=2, image_dim=3,
                                            text_dim=2, modalities=config)
        history = torch.ones(2, 3, 1)
        output = model(history, image_emb=torch.ones(2, 3), text_emb=torch.ones(2, 2),
                       image_available=torch.ones(2, dtype=torch.bool),
                       text_available=torch.ones(2, dtype=torch.bool))
        assert output.shape == (2, 2)
        output.square().mean().backward()
        assert model.sales_proj.weight.grad is not None
    model = MultimodalSalesTransformer(seq_len=3, image_dim=3, text_dim=2).eval()
    history = torch.ones(1, 3, 1)
    text = torch.ones(1, 2)
    with torch.inference_mode():
        masked = model(history, image_emb=torch.ones(1, 3), text_emb=text,
                       image_available=torch.tensor([False]))
        zeroed = model(history, image_emb=torch.zeros(1, 3), text_emb=text)
    torch.testing.assert_close(masked, zeroed)


def test_complete_modality_filter_keeps_original_provenance(embedding_bundle):
    processed, embeddings = embedding_bundle
    selected_path = processed/'selected_articles.csv'
    original_hash = file_sha256(selected_path)
    ids = pd.read_csv(selected_path, dtype={'article_id': str}).article_id.tolist()
    unavailable = ids[0]
    availability_path = embeddings/'availability.csv'
    availability = pd.read_csv(availability_path, dtype={'article_id': str})
    availability.loc[availability.article_id.eq(unavailable), 'image_available'] = False
    availability.to_csv(availability_path, index=False)
    image_path = embeddings/'image/image_embeddings.pt'
    images = torch.load(image_path, weights_only=True)
    images[unavailable] = torch.zeros_like(images[unavailable])
    torch.save(images, image_path)
    metadata_path = embeddings/'metadata.json'
    metadata = json.loads(metadata_path.read_text(encoding='utf-8'))
    metadata['availability_sha256'] = file_sha256(availability_path)
    metadata['image_sha256'] = file_sha256(image_path)
    write_json(metadata_path, metadata)
    dm = HMDataModule(processed/'dataset_index.csv', image_emb_path=image_path,
                      text_emb_path=embeddings/'text/text_embeddings.pt',
                      metadata_path=metadata_path, seq_len=3, pred_len=2,
                      complete_modalities_only=True)
    dm.setup()
    assert dm.article_ids == [ids[1]]
    assert dm.test_dataset[0]['image_available']
    assert file_sha256(selected_path) == original_hash
    assert dm.split_summary['test']['samples'] == 2


def test_stage4_runner_writes_reproducible_results(embedding_bundle, tmp_path):
    processed, embeddings = embedding_bundle
    previous_threads = torch.get_num_threads()
    try:
        torch.set_num_threads(1)
        output = run_stage4(processed, embeddings, tmp_path/'runs',
                            models=['sales_transformer', 'multimodal_mlp', 'fusion_sales',
                                    'fusion_sales_image', 'fusion_sales_text', 'fusion_full'],
                            seeds=[7], seq_len=3, pred_len=2, batch_size=8,
                            epochs=1, patience=1, device='cpu')
    finally:
        torch.set_num_threads(previous_threads)
    manifest = json.loads((output/'run_config.json').read_text(encoding='utf-8'))
    assert manifest['status'] == 'complete'
    assert manifest['complete_article_count'] == 2
    assert len(manifest['model_parameters']) == 6
    result = pd.read_csv(output/'model_results.csv')
    assert set(result.Model) == set(manifest['models'])
    assert result.MAE.notna().all()
    frame = pd.read_csv(output/'predictions/fusion_full_seed7.csv.gz', dtype={'article_id': str})
    assert len(frame) == 8
    assert frame.prediction.ge(0).all()
    assert {'horizon', 'product_group_name', 'sparsity_group'} <= set(frame.columns)
    assert (output/'seed_summary.csv').exists()
    robustness = pd.read_csv(output/'robustness_comparison.csv')
    assert set(robustness.scenario) == {
        'full', 'missing_image', 'missing_text', 'missing_image_text', 'partial_history'}
    assert robustness.split.eq('test').all()
    assert robustness.loc[robustness.scenario.eq('full'), 'MAE_degradation_pct'].iloc[0] == pytest.approx(0)


def test_stage4_smoke_never_reads_test_or_claims_complete(embedding_bundle, tmp_path):
    processed, embeddings = embedding_bundle
    previous_threads = torch.get_num_threads()
    try:
        torch.set_num_threads(1)
        output = run_stage4(processed, embeddings, tmp_path/'runs', models=['fusion_full'],
                            seeds=[7], seq_len=3, pred_len=2, batch_size=8,
                            epochs=1, patience=1, device='cpu', smoke=True)
    finally:
        torch.set_num_threads(previous_threads)
    assert json.loads((output/'run_config.json').read_text())['status'] == 'smoke_complete'
    assert not (output/'seed_summary.csv').exists()
    assert not (output/'predictions').exists()


def test_stage4_pilot_uses_full_validation_without_test(embedding_bundle, tmp_path):
    processed, embeddings = embedding_bundle
    previous_threads = torch.get_num_threads()
    try:
        torch.set_num_threads(1)
        output = run_stage4(processed, embeddings, tmp_path/'runs',
                            models=['fusion_full'], seeds=[7], seq_len=3, pred_len=2,
                            batch_size=8, epochs=1, patience=1, device='cpu',
                            validation_only=True)
    finally:
        torch.set_num_threads(previous_threads)
    manifest = json.loads((output/'run_config.json').read_text())
    assert manifest['status'] == 'validation_complete'
    assert manifest['evaluation_scope'] == 'full_validation'
    result = pd.read_csv(output/'validation_results.csv')
    assert len(result) == 1 and result.best_val_MAE.notna().all()
    assert result.epochs_ran.tolist() == [1]
    robustness = pd.read_csv(output/'robustness_comparison.csv')
    assert len(robustness) == 5 and robustness.split.eq('val').all()
    assert not (output/'predictions').exists()
    assert not (output/'model_results.csv').exists()
