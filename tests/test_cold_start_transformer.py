"""Cold-start Transformer: absent tokens and unobserved weeks must not influence the output."""
import numpy as np
import pandas as pd
import torch

from src.models.cold_start_transformer import ColdStartTransformer
from src.pipeline.analyze_cold_start_transformer import analyze_cold_start_transformer
from src.pipeline.train_cold_start import SCENARIOS, VARIANTS, run_train_cold_start
from test_cold_start_embeddings import _synthetic_inputs


def _batch(size=6, seed=0):
    g = torch.Generator().manual_seed(seed)
    observed = torch.zeros(size, 12, dtype=torch.bool)
    observed[:, 8:] = True
    return dict(history=torch.rand(size, 12, 1, generator=g), observed=observed, context=torch.rand(size, 3, generator=g),
                image=torch.randn(size, 16, generator=g), text=torch.randn(size, 8, generator=g),
                meta=torch.randint(0, 5, (size, 3), generator=g))


def _model():
    torch.manual_seed(0)
    return ColdStartTransformer(True, True, True, [6, 6, 6], image_dim=16, text_dim=8).eval()


def test_unobserved_weeks_do_not_change_the_prediction():
    model, batch = _model(), _batch()
    base = model(**batch)
    changed = dict(batch)
    changed['history'] = batch['history'].clone()
    changed['history'][:, :8] = 99.0  # weeks before launch
    assert torch.allclose(base, model(**changed), atol=1e-6)


def test_an_absent_modality_cannot_influence_the_prediction():
    model, batch = _model(), _batch()
    present = {'image': torch.zeros(6, dtype=torch.bool), 'text': torch.ones(6, dtype=torch.bool),
               'meta': torch.ones(6, dtype=torch.bool)}
    base = model(**batch, present=present)
    changed = dict(batch)
    changed['image'] = torch.randn(6, 16)
    assert torch.allclose(base, model(**changed, present=present), atol=1e-6)
    present['image'] = torch.ones(6, dtype=torch.bool)
    assert not torch.allclose(base, model(**changed, present=present), atol=1e-6)  # present image does matter


def test_variants_use_only_their_own_channels():
    assert not VARIANTS['sales_only']['meta'] and VARIANTS['sales_meta_img_txt_dropout']['dropout'] == 0.2
    assert set(SCENARIOS['no_static']) == {'meta', 'image', 'text'}


def test_training_runs_end_to_end_and_never_reads_test(tmp_path):
    weekly_dir, selected_path, folder = _synthetic_inputs(tmp_path)
    out = run_train_cold_start(weekly_dir, tmp_path / 'articles.csv', selected_path, folder, tmp_path / 'tf',
                               variants=('sales_only', 'sales_meta', 'sales_meta_img_txt', 'sales_meta_img_txt_dropout'), seeds=(42, 43), device='cpu',
                               hyperparameters={'epochs': 2, 'patience': 2, 'd_model': 16, 'nhead': 2,
                                                'dim_feedforward': 32})
    results = pd.read_csv(out / 'transformer_results.csv')
    assert set(results.variant) == {'sales_only', 'sales_meta', 'sales_meta_img_txt', 'sales_meta_img_txt_dropout'}
    assert set(results[results.variant == 'sales_only'].scenario) == {'full'}
    assert {'full', 'no_meta', 'no_image_text', 'no_static'} <= set(results[results.variant == 'sales_meta_img_txt_dropout'].scenario)
    config = pd.read_json(out / 'run_config.json', typ='series')
    assert bool(config['test_evaluated']) is False and config['status'] == 'complete'
    arrays = np.load(out / 'predictions' / 'sales_meta_img_txt_dropout_seed42.npz')
    assert arrays['full'].shape[1] == 2 and (arrays['full'] >= 0).all()
    summary, paired, degradation, _ = analyze_cold_start_transformer(out)
    assert {'sales_meta - sales_only'} <= {f'{a} - {b}' for a, b in zip(paired.A, paired.B)}
    row = paired[(paired.A == 'sales_meta_img_txt_dropout') & (paired.B == 'sales_only') & (paired.scenario == 'no_static')
                 & (paired.age_group == 'all')]
    assert len(row) == 1 and row.seeds.iloc[0] == 2 and row.n_articles.iloc[0] > 0
    assert set(degradation.scenario) >= {'no_static'}


def test_group_dropout_variants_and_extension_subset(tmp_path):
    assert VARIANTS['sales_meta_img_txt_gdrop20']['group'] == 0.2
    assert all(VARIANTS[f'sales_meta_img_txt_gdrop{q}']['dropout'] == 0.2 for q in (10, 20, 30))
    from src.data.cold_start import ColdStartConfig
    from src.features.extract_cold_start_embeddings import build_selected_articles
    from src.pipeline.run_cold_start_baselines import run_cold_start_baselines
    from test_cold_start_embeddings import _synthetic_inputs as make
    weekly_dir, selected_path, folder = make(tmp_path)
    cohort_dir = run_cold_start_baselines(weekly_dir, tmp_path / 'articles.csv', tmp_path / 'small',
                                          config=ColdStartConfig(embedding_sample_per_split=15))
    sample = build_selected_articles(cohort_dir / 'cold_start_articles.csv', tmp_path / 'articles.csv')
    extension = build_selected_articles(cohort_dir / 'cold_start_articles.csv', tmp_path / 'articles.csv', 'train_extension')
    assert set(extension.split) == {'train'} and not (set(sample.article_id) & set(extension.article_id))
    cohort = pd.read_csv(cohort_dir / 'cold_start_articles.csv', dtype={'article_id': str})
    assert set(extension.article_id) | set(sample[sample.split == 'train'].article_id) == set(cohort[cohort.split == 'train'].article_id)


def test_frozen_evaluation_dry_run_on_validation_and_single_read_of_test(tmp_path):
    import pytest
    from src.pipeline.evaluate_cold_start_test import evaluate_cold_start_split
    weekly_dir, selected_path, folder = _synthetic_inputs(tmp_path)
    settings = {'epochs': 2, 'patience': 2, 'd_model': 16, 'nhead': 2, 'dim_feedforward': 32}
    variants = ('sales_only', 'sales_meta', 'sales_meta_img_txt_gdrop20')
    trained = run_train_cold_start(weekly_dir, tmp_path / 'articles.csv', selected_path, folder, tmp_path / 'tf',
                                   variants=variants, seeds=(42, 43), device='cpu', hyperparameters=settings)
    common = dict(weekly_dir=weekly_dir, articles_csv=tmp_path / 'articles.csv', selected_csv=selected_path,
                  embeddings_dir=folder, checkpoints_dir=trained / 'checkpoints', variants=variants, seeds=(42, 43),
                  final_variant='sales_meta_img_txt_gdrop20', settings=settings, device='cpu')
    summary, paired = evaluate_cold_start_split('val', output_dir=tmp_path / 'val_eval', **common)
    assert {'gbm_hm', 'last_value', 'sales_only'} <= set(summary.variant)
    # a dry run on validation must reproduce the validation numbers saved at training time
    trained_full = pd.read_csv(trained / 'transformer_results.csv')
    check = pd.read_csv(tmp_path / 'val_eval' / 'transformer_results.csv')
    key = lambda f: f[(f.scenario == 'full') & (f.age == 'all') & (f.variant == 'sales_meta')].sort_values('seed').MAE_log1p.round(5).tolist()
    assert key(trained_full) == key(check)
    assert not (tmp_path / 'val_eval' / 'test_evaluation_marker.json').exists()

    evaluate_cold_start_split('test', output_dir=tmp_path / 'test_eval', **common)
    assert (tmp_path / 'test_eval' / 'test_evaluation_marker.json').exists()
    with pytest.raises(RuntimeError, match='already evaluated'):
        evaluate_cold_start_split('test', output_dir=tmp_path / 'test_eval', **common)
