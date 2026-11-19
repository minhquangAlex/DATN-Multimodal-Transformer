"""Per-seed paired MAE differences with 95% bootstrap intervals (exploratory, reused test)."""
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'reference/verified/paired_evidence_v1/paired_seed_results.csv'
OUTPUT = ROOT / 'reports/final/assets/stage5_paired_per_seed.png'

ROWS = [
    ('dropout_effect', 'missing_image_text', 'dropout_zero', 'Dropout Zero p=0,2 so với không Dropout\n[Thiếu ảnh & text]'),
    ('dropout_effect', 'missing_image', 'dropout_zero', 'Dropout Zero p=0,2 so với không Dropout\n[Thiếu ảnh]'),
    ('dropout_effect', 'missing_text', 'dropout_zero', 'Dropout Zero p=0,2 so với không Dropout\n[Thiếu text]'),
    ('dropout_effect', 'partial_history', 'dropout_zero', 'Dropout Zero p=0,2 so với không Dropout\n[Lịch sử 6 tuần]'),
    ('mask_strategy', 'missing_image_text', 'dropout_learned', 'Mask học được so với Dropout Zero p=0,2\n[Thiếu ảnh & text]'),
    ('dropout_probability', 'missing_image_text', 'dropout_zero_p03', 'Dropout p=0,3 so với p=0,2\n[Thiếu ảnh & text]'),
    ('stage4_modalities', 'full', 'fusion_full', 'Fusion Full so với Fusion Sales\n[Đủ dữ liệu]'),
]
SEEDS = {42: ('#2563eb', 'o', -0.22), 43: ('#d97706', 's', 0.0), 44: ('#059669', '^', 0.22)}


def main():
    data = pd.read_csv(SOURCE)
    fig, ax = plt.subplots(figsize=(11, 7))
    for position, (family, scenario, left, label) in enumerate(reversed(ROWS)):
        subset = data[(data.family == family) & (data.scenario == scenario) & (data.left_model == left)]
        for _, row in subset.iterrows():
            color, marker, offset = SEEDS[int(row.seed)]
            y = position + offset
            ax.hlines(y, row.CI95_low, row.CI95_high, color=color, linewidth=2)
            ax.plot(row.MAE_difference, y, marker, color=color, markersize=7,
                    label=f'Seed {int(row.seed)}' if position == 0 else None)
    ax.axvline(0, color='black', linestyle='--', linewidth=1)
    ax.set_yticks(range(len(ROWS)))
    ax.set_yticklabels([row[3] for row in reversed(ROWS)])
    ax.set_xlabel('Hiệu MAE (mô hình trái − mô hình phải); giá trị < 0: mô hình trái có MAE thấp hơn')
    ax.set_title('Hiệu MAE ghép cặp và CI 95% bootstrap theo từng seed (thăm dò, test đã dùng lại)')
    ax.grid(axis='x', alpha=0.3)
    ax.legend(loc='lower right')
    fig.tight_layout()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=200, facecolor='white')
    print(f'Wrote {OUTPUT}')


if __name__ == '__main__':
    main()
