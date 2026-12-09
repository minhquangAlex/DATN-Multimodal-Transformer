"""Vẽ lại Hình 7, 8, 9, 10, 11, 13, 14, 15 của báo cáo từ kết quả đã lưu.

Chỉ đọc CSV, không huấn luyện và không tính lại số liệu.
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from render_report_figures import render_stage5_degradation

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'reports/final/assets'
VERIFIED = ROOT / 'reference/verified'
REANALYSIS = VERIFIED / 'stage5_reanalysis_v35'

STAGE4 = {
    'sales_transformer': ('Sales-only', '#0F172A'),
    'fusion_sales': ('Fusion Sales', '#2563EB'),
    'fusion_sales_image': ('Fusion Sales + Image', '#059669'),
    'fusion_sales_text': ('Fusion Sales + Text', '#D97706'),
    'fusion_full': ('Fusion Full', '#DC2626'),
    'multimodal_mlp': ('MLP Multimodal', '#7C3AED'),
}
STAGE5 = {
    'full_training': ('Không Dropout', '#DC2626', 'o'),
    'dropout_zero': ('Dropout Zero (p = 0.2)', '#059669', 'D'),
    'dropout_zero_p03': ('Dropout Zero (p = 0.3)', '#D97706', '^'),
    'dropout_learned': ('Mask học được (p = 0.2)', '#7C3AED', 's'),
}
MAIN3 = ('full_training', 'dropout_zero', 'dropout_learned')

STYLE = {'font.size': 9, 'axes.titlesize': 10, 'text.color': '#0F172A', 'axes.labelcolor': '#0F172A',
         'xtick.color': '#334155', 'ytick.color': '#334155', 'axes.spines.top': False,
         'axes.spines.right': False, 'axes.grid': True, 'grid.alpha': .25}


def finish(fig, name, handles_from, ncol):
    handles, labels = handles_from.get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=ncol, frameon=False, bbox_to_anchor=(.5, 0))
    fig.savefig(ASSETS / f'{name}.png', dpi=220, facecolor='white', bbox_inches='tight')
    plt.close(fig)


def histories(paths_by_name):
    return {name: pd.concat([pd.read_csv(p) for p in paths]) for name, paths in paths_by_name.items()}


def learning_curves(name, data, styles, ncol):
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4))
    for key, frame in data.items():
        label, color = styles[key][:2]
        for ax, column in zip(axes, ('train_loss', 'val_MAE')):
            curve = frame.groupby('epoch')[column].agg(['mean', 'std'])
            ax.plot(curve.index, curve['mean'], color=color, lw=1.4, label=label)
            spread = curve['std'].fillna(0)
            ax.fill_between(curve.index, curve['mean'] - spread, curve['mean'] + spread, color=color, alpha=.1, lw=0)
    axes[0].set(title='Train loss', xlabel='Epoch', ylabel='MSE trên log1p')
    axes[1].set(title='Validation MAE', xlabel='Epoch', ylabel='MAE (đơn vị lượng bán)')
    fig.tight_layout(rect=(0, .13, 1, 1))
    finish(fig, name, axes[0], ncol)


def horizon_bars(name, frame, key, styles, order, ncol):
    fig, ax = plt.subplots(figsize=(7.2, 3.5))
    table = frame.groupby([key, 'group_value']).MAE.mean()
    width = .8 / len(order)
    for i, model in enumerate(order):
        label, color = styles[model][:2]
        values = [table[model, h] for h in ('1', '2')]
        x = np.arange(2) + (i - (len(order) - 1) / 2) * width
        ax.bar(x, values, width * .92, color=color, label=label)
        for xi, value in zip(x, values):
            ax.text(xi, value + .01, f'{value:.3f}', ha='center', va='bottom', fontsize=7,
                    rotation=90 if len(order) > 4 else 0)
    ax.set_xticks(range(2), ['Horizon 1 (tuần t + 1)', 'Horizon 2 (tuần t + 2)'])
    ax.set_ylabel('MAE test (trung bình ba seed)')
    ax.set_ylim(0, 1.2)
    ax.grid(axis='x', visible=False)
    fig.tight_layout(rect=(0, .13 if len(order) > 4 else .08, 1, 1))
    finish(fig, name, ax, ncol)


def rate_panel(ax, rates, scenario, experiments, errors):
    for key in experiments:
        label, color, marker = STAGE5[key]
        part = rates[(rates.experiment == key) & (rates.scenario == scenario)].sort_values('missing_fraction')
        ax.errorbar(part.missing_fraction * 100, part.MAE_mean, yerr=part.MAE_std if errors else None,
                    color=color, marker=marker, ms=3.5, lw=1.3, capsize=2, label=label)
    ax.set(xlabel='Sản phẩm bị thiếu (%)', ylabel='MAE test')


def main():
    with plt.rc_context(STYLE):
        runs4 = VERIFIED / 'stage4_main_v21/checkpoints'
        data = histories({m: sorted(runs4.glob(f'seed*/{m}_history.csv')) for m in STAGE4})
        learning_curves('stage4_learning_curves', data, STAGE4, 3)

        runs5 = ROOT / 'results/stage5-v33/extracted/full'
        data = histories({m: sorted(runs5.glob(f'{m}/*/checkpoints/seed*/fusion_full_history.csv')) for m in MAIN3})
        learning_curves('stage5_learning_curves', data, STAGE5, 3)

        detail = pd.read_csv(VERIFIED / 'stage4_main_v21/detailed_metrics.csv', dtype={'group_value': str})
        horizon_bars('stage4_horizon_mae', detail[detail.group_type == 'horizon'], 'Model', STAGE4, list(STAGE4), 3)

        breakdown = pd.read_csv(REANALYSIS / 'breakdown_metrics.csv', dtype={'group_value': str})
        part = breakdown[(breakdown.group_type == 'horizon') & (breakdown.scenario == 'missing_image_text')]
        horizon_bars('stage5_missing_both_by_horizon', part, 'experiment', STAGE5, list(MAIN3), 3)

        rates = pd.read_csv(REANALYSIS / 'missing_rate_summary.csv')
        titles = {'missing_image': 'Mất ảnh', 'missing_text': 'Mất văn bản',
                  'missing_image_text': 'Mất cả ảnh và văn bản', 'partial_history': 'Lịch sử còn 6 tuần'}
        fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.6))
        for ax, (scenario, title) in zip(axes.flat, titles.items()):
            rate_panel(ax, rates, scenario, MAIN3, errors=True)
            ax.set_title(title)
        fig.tight_layout(rect=(0, .06, 1, 1))
        finish(fig, 'stage5_missing_rate_curve', axes[0, 0], 3)

        fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.6))
        for ax, (scenario, title), tag in zip(axes.flat, list(titles.items())[:3], 'abc'):
            rate_panel(ax, rates, scenario, STAGE5, errors=False)
            ax.set_title(f'({tag}) {title}')
            ax.set_ylim(.92, 1.0)
        weeks = {'partial_history_3': 3, 'partial_history': 6, 'partial_history_9': 9, 'full': 12}
        ax = axes[1, 1]
        for key, (label, color, marker) in STAGE5.items():
            mine = rates[rates.experiment == key]
            full = mine[(mine.scenario == 'partial_history') & (mine.missing_fraction == 0)].MAE_mean.iloc[0]
            cut = mine[(mine.missing_fraction == 1) & mine.scenario.isin(weeks)]
            points = {weeks[s]: v for s, v in zip(cut.scenario, cut.MAE_mean)} | {12: full}
            ax.plot(sorted(points), [points[w] for w in sorted(points)], color=color, marker=marker, ms=3.5, lw=1.3)
        ax.set(title='(d) Cắt ngắn lịch sử', xlabel='Số tuần lịch sử còn lại', ylabel='MAE test')
        ax.set_xticks([3, 6, 9, 12])
        fig.tight_layout(rect=(0, .08, 1, 1))
        finish(fig, 'stage5_final_curves', axes[0, 0], 2)

        ablation = pd.read_csv(next((ROOT / 'results').glob('**/validation_ablation_summary.csv')))
        names = {'all_p01': 'Cả ba kênh, p = 0.1', 'all_p02': 'Cả ba kênh, p = 0.2',
                 'all_p03': 'Cả ba kênh, p = 0.3', 'image_p02': 'Chỉ che ảnh, p = 0.2',
                 'text_p02': 'Chỉ che văn bản, p = 0.2', 'history_p02': 'Chỉ che lịch sử, p = 0.2'}
        ablation = ablation.sort_values('best_val_MAE', ascending=False)
        fig, ax = plt.subplots(figsize=(7.2, 3))
        y = range(len(ablation))
        ax.plot(ablation.best_val_MAE, y, 'o', color='#2563EB')
        for yi, value in zip(y, ablation.best_val_MAE):
            ax.annotate(f'{value:.4f}', (value, yi), xytext=(7, 0), textcoords='offset points', va='center', fontsize=8)
        ax.set_yticks(y, [names[c] for c in ablation.config])
        ax.set_xlim(1.385, 1.415)
        ax.set_xlabel('MAE validation tốt nhất (seed 42; trục hoành không bắt đầu từ 0)')
        fig.tight_layout()
        fig.savefig(ASSETS / 'stage5_validation_ablation.png', dpi=220, facecolor='white')
        plt.close(fig)

    render_stage5_degradation()


if __name__ == '__main__':
    main()
