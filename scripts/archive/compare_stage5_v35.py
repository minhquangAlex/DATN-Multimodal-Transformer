"""Compare the version-35 candidate directly with the fixed p=0.2 run."""
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.pipeline.summarize_stage5_final import _article_errors, _paired_difference


def main():
    root = ROOT/'results/stage5-v35/extracted'
    source = root/'reanalysis/predictions'
    scenarios = ('full', 'missing_image', 'missing_text', 'missing_image_text',
                 'partial_history', 'partial_history_3', 'partial_history_9')
    rows = []
    for scenario in scenarios:
        for seed in (42, 43, 44):
            candidate = _article_errors(
                source/'dropout_zero_p03'/f'seed{seed}_{scenario}.csv.gz')
            reference = _article_errors(
                source/'dropout_zero'/f'seed{seed}_{scenario}.csv.gz')
            rows.append({'scenario': scenario, 'seed': seed,
                         'candidate': 'dropout_zero_p03', 'reference': 'dropout_zero_p02',
                         **_paired_difference(candidate, reference, 2026+seed, 1000)})
    frame = pd.DataFrame(rows)
    frame.to_csv(root/'p03_vs_p02_paired.csv', index=False)
    summary = frame.groupby('scenario').agg(
        MAE_difference_mean=('MAE_difference', 'mean'),
        MAE_difference_sd=('MAE_difference', 'std'),
        seeds=('seed', 'nunique')).reset_index()
    summary.to_csv(root/'p03_vs_p02_summary.csv', index=False)
    print(summary.to_string(index=False))


if __name__ == '__main__':
    main()
