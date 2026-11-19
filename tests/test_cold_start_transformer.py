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
