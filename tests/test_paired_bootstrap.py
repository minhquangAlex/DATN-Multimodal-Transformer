"""Paired product/origin bootstrap used for the exploratory Stage 4-5 comparisons."""
import numpy as np
import pandas as pd
import pytest

from src.pipeline.evaluate_paired_evidence import KEYS, _compare, _resample_weights


def _panel(errors, articles=30, origins=('2020-W27', '2020-W28', '2020-W29', '2020-W30')):
    """Complete (article, origin, horizon) grid whose absolute error is `errors`."""
    index = pd.MultiIndex.from_product(
        [[f'a{i:03d}' for i in range(articles)], list(origins), [1, 2]], names=KEYS)
    frame = pd.DataFrame({'actual': 5.0}, index=index)
    frame['prediction'] = frame.actual + errors
    return frame.sort_index()


def test_resample_weights_preserve_totals_and_are_reproducible():
    products, origins = _resample_weights(article_count=20, origin_count=5, repetitions=50, seed=7)
    assert products.shape == (50, 20) and origins.shape == (50, 5)
    assert (products.sum(axis=1) == 20).all()
    assert (origins.sum(axis=1) == 5).all()
    again_products, again_origins = _resample_weights(20, 5, 50, 7)
    assert np.array_equal(products, again_products) and np.array_equal(origins, again_origins)


def test_better_model_gets_negative_difference_and_interval_below_zero():
    rng = np.random.default_rng(0)
    left = _panel(errors=0.5)
    right = _panel(errors=1.5)
    right['prediction'] = right.actual + 1.5 + rng.normal(0, 0.01, len(right))
    result = _compare(left, right, repetitions=200, bootstrap_seed=1)
    assert result['MAE_difference'] == pytest.approx(left_mae(left) - left_mae(right))
    assert result['MAE_difference'] < 0
    assert result['CI95_high'] < 0
    assert result['n_articles'] == 30 and result['n_origins'] == 4
    assert result['n_predictions'] == 30 * 4 * 2


def left_mae(frame):
    return float((frame.actual - frame.prediction).abs().mean())


def test_identical_models_have_zero_difference_and_interval_around_zero():
    frame = _panel(errors=1.0)
    result = _compare(frame, frame.copy(), repetitions=100, bootstrap_seed=3)
    assert result['MAE_difference'] == 0
    assert result['CI95_low'] <= 0 <= result['CI95_high']


def test_mismatched_keys_are_rejected():
    left = _panel(errors=1.0)
    right = _panel(errors=1.0, articles=29)
    with pytest.raises(ValueError, match='identical product/origin/horizon keys'):
        _compare(left, right, repetitions=10, bootstrap_seed=0)


def test_different_targets_are_rejected():
    left = _panel(errors=1.0)
    right = left.copy()
    right['actual'] = right.actual + 1.0
    with pytest.raises(ValueError, match='identical targets'):
        _compare(left, right, repetitions=10, bootstrap_seed=0)


def test_incomplete_grid_is_rejected():
    left = _panel(errors=1.0).iloc[:-1]
    right = left.copy()
    with pytest.raises(ValueError, match='complete product/origin/horizon grid'):
        _compare(left, right, repetitions=10, bootstrap_seed=0)
