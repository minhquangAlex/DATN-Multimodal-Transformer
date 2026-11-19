"""Embedding baselines: neighbour priors, shuffle control, paired bootstrap, and an end-to-end smoke run."""
import numpy as np
import pandas as pd
import torch

from src.config import file_sha256, write_json
from src.data.build_weekly_sales import week_calendar
from src.data.cold_start import CATEGORICAL_COLUMNS
from src.features.extract_cold_start_embeddings import build_selected_articles
from src.pipeline.run_cold_start_baselines import run_cold_start_baselines
from src.pipeline.run_cold_start_embedding_baselines import (AGE_GROUPS, COMPARISONS, knn_prior,
                                                              paired_bootstrap, run_cold_start_embedding_baselines,
                                                              shuffle_within_splits)

CALENDAR = week_calendar('2018-09-20', '2020-09-22')


def test_shuffle_keeps_embeddings_inside_their_split():
    values = np.arange(12, dtype=np.float32).reshape(6, 2)
    split = np.array(['train'] * 4 + ['val'] * 2)
    shuffled = shuffle_within_splits(values, split, seed=1)
    assert sorted(shuffled[:4, 0]) == sorted(values[:4, 0]) and sorted(shuffled[4:, 0]) == sorted(values[4:, 0])
    assert not np.array_equal(shuffled[:4], values[:4])


def test_knn_prior_uses_nearest_training_targets_and_falls_back_for_missing_embeddings():
    train = np.array([[1, 0], [0.99, 0.14], [0, 1]], dtype=np.float32)
    train /= np.linalg.norm(train, axis=1, keepdims=True)
    targets = np.array([[10.0, 20.0], [30.0, 40.0], [1000.0, 2000.0]])
    queries = np.array([[1, 0], [0, 0]], dtype=np.float32)
    out = knn_prior(train, targets, queries, fallback=np.array([7.0, 8.0]), k=2)
    assert out[0].tolist() == [20.0, 30.0]            # median of the two nearest rows
    assert out[1].tolist() == [7.0, 8.0]              # zero embedding -> fallback


def test_paired_bootstrap_reports_a_consistent_improvement():
    rng = np.random.default_rng(0)
    article = np.repeat(np.arange(200), 3)
    loss_b = rng.random(600)
    result = paired_bootstrap(loss_b - 0.1, loss_b, article, np.ones(600, dtype=bool), repetitions=200)
    assert result['mean_difference'] == np.float64(-0.1).round(10) or abs(result['mean_difference'] + 0.1) < 1e-9
    assert result['CI95_high'] < 0 and result['n_articles'] == 200


def _synthetic_inputs(tmp_path, n=260, dim_image=32, dim_text=24):
    rng = np.random.default_rng(3)
    complete = CALENDAR[CALENDAR.is_complete_week].year_week.tolist()
    rows = []
    for i in range(n):
        start = int(rng.integers(13, 98))
        for offset in range(int(rng.integers(5, 12))):
            if start + offset < len(complete):
                rows.append({'article_id': f'{i:010d}', 'year_week': complete[start + offset],
                             'demand': int(rng.integers(1, 20))})
    weekly_dir = tmp_path / 'weekly'
    weekly_dir.mkdir()
    pd.DataFrame(rows).to_csv(weekly_dir / 'weekly_sales_all.csv', index=False)
    CALENDAR.to_csv(weekly_dir / 'week_calendar.csv', index=False)
    ids = [f'{i:010d}' for i in range(n)]
    articles = pd.DataFrame({'article_id': ids, 'prod_name': 'p', 'product_type_name': 't', 'detail_desc': 'd',
                             'colour_group_name': 'c', 'department_name': 'd', 'section_name': 's',
                             'garment_group_name': 'g',
                             **{c: rng.integers(1, 4, n) for c in CATEGORICAL_COLUMNS if c != 'product_group_name'},
                             'product_group_name': rng.choice(['A', 'B'], n)})
    articles.to_csv(tmp_path / 'articles.csv', index=False)
    cohort_dir = run_cold_start_baselines(weekly_dir, tmp_path / 'articles.csv', tmp_path / 'cold')
    selected = build_selected_articles(cohort_dir / 'cold_start_articles.csv', tmp_path / 'articles.csv')
    selected_path = tmp_path / 'selected_articles.csv'
    selected.to_csv(selected_path, index=False)
    folder = tmp_path / 'embeddings'
    (folder / 'image').mkdir(parents=True)
    (folder / 'text').mkdir()
    keys = selected.article_id.tolist()
    torch.save({k: torch.nn.functional.normalize(torch.randn(dim_image), dim=0) for k in keys}, folder / 'image/image_embeddings.pt')
    torch.save({k: torch.nn.functional.normalize(torch.randn(dim_text), dim=0) for k in keys}, folder / 'text/text_embeddings.pt')
    pd.DataFrame({'article_id': keys, 'image_available': True, 'image_status': 'ok', 'text_available': True}).to_csv(
        folder / 'availability.csv', index=False)
    write_json(folder / 'metadata.json', {
        'schema_version': 2, 'image_dim': dim_image, 'text_dim': dim_text,
        'selected_articles_sha256': file_sha256(selected_path),
        'image_sha256': file_sha256(folder / 'image/image_embeddings.pt'),
        'text_sha256': file_sha256(folder / 'text/text_embeddings.pt'),
        'availability_sha256': file_sha256(folder / 'availability.csv')})
    return weekly_dir, selected_path, folder


def test_embedding_baselines_run_end_to_end_without_reading_test(tmp_path):
    weekly_dir, selected_path, folder = _synthetic_inputs(tmp_path)
    out = run_cold_start_embedding_baselines(weekly_dir, tmp_path / 'articles.csv', selected_path, folder, tmp_path / 'emb_out')
    results = pd.read_csv(out / 'embedding_baseline_results.csv')
    assert set(results.split) == {'val'}
    assert {'hm', 'hm_both', 'hm_both_shuffled_s42', 'knn_image', 'knn_text', 'knn_both', 'group_age_median'} <= set(results.baseline)
    paired = pd.read_csv(out / 'embedding_paired_differences.csv')
    assert len(paired) == len(COMPARISONS) * len(AGE_GROUPS)
    config = pd.read_json(out / 'run_config.json', typ='series')
    assert bool(config['test_evaluated']) is False and config['status'] == 'complete'
