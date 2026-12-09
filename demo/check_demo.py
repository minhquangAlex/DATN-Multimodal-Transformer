"""Đối chiếu dự báo của demo với artifact trên toàn test: python demo/check_demo.py"""
import numpy as np
import pandas as pd

import core

SCENARIOS = {'full': {}, 'missing_image_text': {'image': False, 'text': False},
             'partial_history_3': {'history_keep_weeks': 3}}

dm = core.load_data()
models = core.load_models(dm)
batches = list(dm.test_dataloader())
actual = np.concatenate([b['target'].numpy() for b in batches])
summary = pd.read_csv(core.ROOT / 'results/missing_gaps_v1/metrics_summary.csv')
summary = summary[summary.group == 'all'].set_index(['model', 'scenario']).MAE_mean

worst = 0.0
for name, trainers in models.items():
    key = core.MODELS[name][0]
    for scenario, config in SCENARIOS.items():
        if (key, scenario) not in summary.index:
            continue
        mae = np.abs(core.predict(trainers, batches, {'history_keep_weeks': 12, **config}) - actual).mean()
        gap = abs(mae - summary[(key, scenario)])
        worst = max(worst, gap)
        print(f'{key:18s} {scenario:20s} demo {mae:.4f}  artifact {summary[(key, scenario)]:.4f}')
assert worst < 5e-4, worst
print(f'KHỚP, lệch lớn nhất {worst:.2e}')
