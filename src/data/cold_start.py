"""Cold-start cohort: articles are followed from their first observed sale.

An article's launch week is the first complete week with a sale. Splits are
assigned by launch week, so train/validation/test contain disjoint products and
every target week lies in the same split as the launch week. Nothing is selected
on later sales. The launch week itself is always part of the history, never of
the target, because it is positive by construction.
"""
from dataclasses import dataclass
import numpy as np
import pandas as pd

from src.config import DataConfig
from src.data.splits import assign_time_split

AGES = (1, 2, 3, 4, 6, 8, 12)
CATEGORICAL_COLUMNS = ('product_type_no', 'product_group_name', 'graphical_appearance_no',
                       'colour_group_code', 'perceived_colour_value_id', 'perceived_colour_master_id',
                       'department_no', 'index_code', 'index_group_no', 'section_no', 'garment_group_no')


@dataclass(frozen=True)
class ColdStartConfig:
    train_end: str = DataConfig().train_end
    val_end: str = DataConfig().val_end
    horizon: int = 2
    max_history: int = 12
    ages: tuple = AGES
    min_launch_index: int = 13  # guard against products already on sale when the data starts
    embedding_sample_per_split: int = 8000
    seed: int = 42


def weekly_matrix(weekly, calendar, config=ColdStartConfig()):
    """Dense article x complete-week matrix plus the split label of every week."""
    weeks = calendar[calendar.is_complete_week.astype(bool)].copy()
    weeks = assign_time_split(weeks.sort_values('year_week'), config.train_end, config.val_end)
    week_ids = weeks.year_week.tolist()
    rows = weekly[weekly.year_week.isin(set(week_ids))]
    if rows.duplicated(['article_id', 'year_week']).any() or (rows.demand < 0).any():
        raise ValueError('Weekly sales must be unique per article/week and nonnegative')
    pivot = rows.pivot(index='article_id', columns='year_week', values='demand').reindex(columns=week_ids)
    matrix = pivot.fillna(0).to_numpy(dtype=np.float32)
    return pivot.index.to_numpy(), week_ids, weeks.split.to_numpy(), matrix


def launch_table(article_ids, week_ids, labels, matrix, config=ColdStartConfig()):
    """First observed sale per article; products launched too early are dropped."""
    sold = matrix > 0
    has_sale = sold.any(axis=1)
    first = np.where(has_sale, sold.argmax(axis=1), -1)
    keep = has_sale & (first >= config.min_launch_index)
    table = pd.DataFrame({'article_id': article_ids[keep], 'launch_index': first[keep],
                          'row': np.flatnonzero(keep)})
    table['launch_week'] = [week_ids[i] for i in table.launch_index]
    table['split'] = labels[table.launch_index.to_numpy()]
    return table


def build_samples(matrix, launch, labels, config=ColdStartConfig()):
    """One sample per (article, age): history up to the origin, targets after it."""
    horizon, length, n_weeks = config.horizon, config.max_history, matrix.shape[1]
    parts, histories, observed, targets = [], [], [], []
    launch_index = launch.launch_index.to_numpy()
    rows = launch.row.to_numpy()
    for age in config.ages:
        origin = launch_index + age
        valid = origin + horizon - 1 < n_weeks
        target_idx = np.minimum(origin[:, None] + np.arange(horizon)[None, :], n_weeks - 1)
        same_split = (labels[target_idx] == labels[launch_index][:, None]).all(axis=1)
        valid &= same_split
        if not valid.any():
            continue
        o, l, r = origin[valid], launch_index[valid], rows[valid]
        window = o[:, None] + np.arange(-length, 0)[None, :]
        seen = window >= l[:, None]
        history = np.where(seen, matrix[r[:, None], np.clip(window, 0, n_weeks - 1)], 0).astype(np.float32)
        target = matrix[r[:, None], o[:, None] + np.arange(horizon)[None, :]]
        meta = launch[valid][['article_id', 'launch_week', 'split']].copy()
        meta['age'] = age
        meta['origin_index'] = o
        parts.append(meta)
        histories.append(history)
        observed.append(seen)
        targets.append(target)
    if not parts:
        raise ValueError('No cold-start samples; check cutoffs and horizon')
    return (pd.concat(parts, ignore_index=True), np.concatenate(histories),
            np.concatenate(observed), np.concatenate(targets))


def assert_no_future_information(meta, history, observed, launch_index_by_article):
    """History must never include weeks before launch (zeros are unobserved) or after the origin."""
    launch = meta.article_id.map(launch_index_by_article).to_numpy()
    if (meta.origin_index.to_numpy() != launch + meta.age.to_numpy()).any():
        raise ValueError('Origin must be exactly age weeks after the launch week')
    if (history[~observed] != 0).any():
        raise ValueError('Unobserved weeks must be zero')
    if (observed.sum(axis=1) != np.minimum(meta.age.to_numpy(), observed.shape[1])).any():
        raise ValueError('Observed length must equal the product age (capped by the window)')
    first_observed = history[np.arange(len(history)), observed.argmax(axis=1)]
    if (first_observed <= 0).any():
        raise ValueError('The launch week must contain the first sale')


def select_embedding_sample(launch, articles, config=ColdStartConfig()):
    """Deterministic stratified sample per split; uses only launch week and catalogue group."""
    group = launch.article_id.map(articles.set_index('article_id').product_group_name).fillna('Unknown')
    chosen = []
    rng = np.random.default_rng(config.seed)
    for split, frame in launch.assign(group=group).groupby('split'):
        cap = config.embedding_sample_per_split
        if len(frame) <= cap:
            chosen.extend(frame.article_id)
            continue
        share = cap / len(frame)
        for _, part in frame.groupby('group'):
            take = max(1, int(round(len(part) * share)))
            chosen.extend(rng.choice(part.article_id.to_numpy(), size=min(take, len(part)), replace=False))
    return set(chosen)


def encode_metadata(articles, train_ids, min_count=20, max_levels=250):
    """Integer codes fitted on training articles only; unseen or rare levels map to 0."""
    train = articles[articles.article_id.isin(set(train_ids))]
    encoded = pd.DataFrame({'article_id': articles.article_id.to_numpy()})
    for column in CATEGORICAL_COLUMNS:
        counts = train[column].value_counts()
        levels = counts[counts >= min_count].index[:max_levels]
        mapping = {level: code for code, level in enumerate(levels, start=1)}
        encoded[column] = articles[column].map(mapping).fillna(0).astype(int).to_numpy()
    return encoded.set_index('article_id')
