"""Vẽ MAE log1p theo tuổi sản phẩm (test cold-start, run v56). Chỉ đọc CSV đã có."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
data = pd.read_csv(ROOT / 'results/kaggle-downloads/v56-run-b/results/cold_start_v1_test/transformer_by_age.csv',
                   index_col='variant')
ages = ['1', '2', '3', '4', '6', '8']
series = [('last_value', 'Last Value', ':'), ('gbm_hm', 'GBM', '--'), ('sales_only', 'Chỉ chuỗi bán', '-'),
          ('sales_meta', 'Chuỗi bán + metadata', '-'), ('sales_meta_img_txt', 'Thêm ảnh và văn bản', '-')]
fig, ax = plt.subplots(figsize=(8, 4.5))
for key, label, style in series:
    ax.plot([int(a) for a in ages], data.loc[key, ages], style, marker='o', ms=4, label=label)
ax.set(xlabel='Tuổi sản phẩm (tuần)', ylabel='MAE log1p (test)', xticks=[int(a) for a in ages])
ax.grid(alpha=0.3)
ax.legend()
fig.tight_layout()
fig.savefig(ROOT / 'reports/final/assets/coldstart_age.png', dpi=200)
