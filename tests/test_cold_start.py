"""Cold-start cohort: disjoint splits, launch-week history only, no future information."""
import numpy as np
import pandas as pd
import pytest

from src.data.build_weekly_sales import week_calendar
from src.data.cold_start import (CATEGORICAL_COLUMNS, ColdStartConfig, assert_no_future_information,
                                 build_samples, encode_metadata, launch_table, select_embedding_sample,
                                 weekly_matrix)
from src.pipeline.run_cold_start_baselines import run_cold_start_baselines

CALENDAR = week_calendar('2018-09-20', '2020-09-22')
CONFIG = ColdStartConfig(ages=(1, 2, 3), min_launch_index=2)


def _weekly(launches, length=8):
    """Each article sells 3 units from its launch week for `length` weeks."""
    complete = CALENDAR[CALENDAR.is_complete_week].year_week.tolist()
    rows = []
    for article, start in launches.items():
        for offset in range(length):
            if start + offset < len(complete):
                rows.append({'article_id': article, 'year_week': complete[start + offset], 'demand': 3 + offset})
    return pd.DataFrame(rows)


@pytest.fixture
def cohort():
    # indices: train weeks 0..79, validation 80..91, test 92..103
    launches = {'a_early': 0, 'a_train': 10, 'a_val': 83, 'a_test': 94, 'a_late': 103}
    weekly = _weekly(launches)
    ids, week_ids, labels, matrix = weekly_matrix(weekly, CALENDAR, CONFIG)
    launch = launch_table(ids, week_ids, labels, matrix, CONFIG)
    return ids, week_ids, labels, matrix, launch


def test_launch_week_is_first_sale_and_old_products_are_dropped(cohort):
    ids, week_ids, labels, matrix, launch = cohort
    assert set(launch.article_id) == {'a_train', 'a_val', 'a_test', 'a_late'}
    row = launch.set_index('article_id')
    assert row.loc['a_train', 'launch_index'] == 10 and row.loc['a_train', 'split'] == 'train'
    assert row.loc['a_val', 'split'] == 'val' and row.loc['a_test', 'split'] == 'test'


def test_samples_use_history_from_launch_and_targets_after_origin(cohort):
    ids, week_ids, labels, matrix, launch = cohort
    meta, history, observed, target = build_samples(matrix, launch, labels, CONFIG)
    assert_no_future_information(meta, history, observed, launch.set_index('article_id').launch_index)
    sample = meta[(meta.article_id == 'a_train') & (meta.age == 2)].index[0]
    assert observed[sample].sum() == 2 and history[sample, -2:].tolist() == [3.0, 4.0]
    assert history[sample, :-2].sum() == 0
    assert target[sample].tolist() == [5.0, 6.0]


def test_targets_never_cross_split_boundaries_and_products_are_disjoint(cohort):
    ids, week_ids, labels, matrix, launch = cohort
    meta, _, _, _ = build_samples(matrix, launch, labels, CONFIG)
    assert meta.groupby('article_id').split.nunique().max() == 1
    # a_val launches at week 83: age 3 needs weeks 86,87 which are inside validation; a_late has no room.
    assert 'a_late' not in set(meta.article_id)
    for _, row in meta.iterrows():
        target_weeks = [row.origin_index, row.origin_index + 1]
        assert all(labels[w] == row.split for w in target_weeks)


def test_changing_sales_after_the_origin_does_not_change_inputs(cohort):
    ids, week_ids, labels, matrix, launch = cohort
    meta, history, observed, _ = build_samples(matrix, launch, labels, CONFIG)
    changed = matrix.copy()
    row = int(np.flatnonzero(ids == 'a_train')[0])
    changed[row, 14:] = 999  # weeks from index 14 onward are after every a_train origin (<= 13)
    meta2, history2, observed2, target2 = build_samples(changed, launch, labels, CONFIG)
    mask = (meta.article_id == 'a_train').to_numpy()
    assert np.array_equal(history[mask], history2[mask]) and np.array_equal(observed[mask], observed2[mask])
    age3 = ((meta2.article_id == 'a_train') & (meta2.age == 3)).to_numpy()
    assert target2[age3].tolist() == [[6.0, 999.0]]  # the target week that was changed does move; inputs do not


def test_leakage_guard_rejects_nonzero_unobserved_history(cohort):
    ids, week_ids, labels, matrix, launch = cohort
    meta, history, observed, _ = build_samples(matrix, launch, labels, CONFIG)
    tampered = history.copy()
    tampered[0, 0] = 1.0
    with pytest.raises(ValueError, match='Unobserved weeks must be zero'):
        assert_no_future_information(meta, tampered, observed, launch.set_index('article_id').launch_index)


def test_metadata_encoder_is_fitted_on_training_articles_only():
    articles = pd.DataFrame({'article_id': [f'x{i}' for i in range(60)] + ['val_only'],
                             **{column: [1] * 40 + [2] * 20 + [3] for column in CATEGORICAL_COLUMNS}})
    codes = encode_metadata(articles, [f'x{i}' for i in range(60)], min_count=5)
    assert codes.loc['val_only', 'product_type_no'] == 0       # level absent from training
    assert codes.loc['x0', 'product_type_no'] > 0


def test_embedding_sample_is_deterministic_and_capped(cohort):
    ids, week_ids, labels, matrix, launch = cohort
    articles = pd.DataFrame({'article_id': launch.article_id, 'product_group_name': ['G'] * len(launch)})
    config = ColdStartConfig(embedding_sample_per_split=1)
    first = select_embedding_sample(launch, articles, config)
    assert first == select_embedding_sample(launch, articles, config)
    assert len(first) == launch.split.nunique()


def test_pipeline_keeps_the_test_cohort_unread_by_default(tmp_path):
    rng = np.random.default_rng(0)
    complete = CALENDAR[CALENDAR.is_complete_week].year_week.tolist()
    rows = []
    for i in range(240):
        start = int(rng.integers(13, 98))
        for offset in range(int(rng.integers(4, 12))):
            if start + offset < len(complete):
                rows.append({'article_id': f'{i:010d}', 'year_week': complete[start + offset],
                             'demand': int(rng.integers(1, 20))})
    weekly_dir = tmp_path / 'weekly'
    weekly_dir.mkdir()
    pd.DataFrame(rows).to_csv(weekly_dir / 'weekly_sales_all.csv', index=False)
    CALENDAR.to_csv(weekly_dir / 'week_calendar.csv', index=False)
    articles = pd.DataFrame({'article_id': [f'{i:010d}' for i in range(240)],
                             **{c: rng.integers(1, 4, 240) for c in CATEGORICAL_COLUMNS if c != 'product_group_name'},
                             'product_group_name': rng.choice(['A', 'B'], 240)})
    articles.to_csv(tmp_path / 'articles.csv', index=False)
    out = run_cold_start_baselines(weekly_dir, tmp_path / 'articles.csv', tmp_path / 'out')
    results = pd.read_csv(out / 'baseline_results.csv')
    assert set(results.split) == {'val'}
    config = pd.read_json(out / 'run_config.json', typ='series')
    assert config['status'] == 'complete' and bool(config['test_evaluated']) is False
    assert {'zero', 'last_value', 'gbm_history_metadata'} <= set(results.baseline)
