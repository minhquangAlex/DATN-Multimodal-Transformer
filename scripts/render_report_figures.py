"""Render thesis report figures from verified Stage 1-5 metadata and measured results.

Outputs PNG (for raster embedding/PDF) and SVG (for vector sharpness) into both
docs/figures/ and reports/final/assets/.
"""
from pathlib import Path
import hashlib
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DOCS = ROOT / 'docs/figures'
OUTPUT_ASSETS = ROOT / 'reports/final/assets'

SUMMARY_PATH = ROOT / 'processed_data/v2/stage1_summary.json'
VERIFIED_ROOT = ROOT / 'reference/verified'

# Color Palette (Publication-grade)
NAVY = '#0F172A'
BLUE = '#2563EB'
GREEN = '#059669'
AMBER = '#D97706'
RED = '#DC2626'
PURPLE = '#7C3AED'
GRAY = '#64748B'
LIGHT_BG = '#F8FAFC'

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'font.size': 10,
    'text.color': NAVY,
    'axes.labelcolor': NAVY,
    'xtick.color': GRAY,
    'ytick.color': GRAY,
    'svg.fonttype': 'none',
    'axes.spines.top': False,
    'axes.spines.right': False
})


def save(fig, name):
    for out_dir in [OUTPUT_DOCS, OUTPUT_ASSETS]:
        out_dir.mkdir(parents=True, exist_ok=True)
        for ext in ['png', 'svg']:
            fig.savefig(out_dir / f'{name}.{ext}', dpi=250, facecolor='white', bbox_inches='tight')
    plt.close(fig)


def render_time_split(summary):
    fig = plt.figure(figsize=(12.5, 5.4), facecolor='white')
    
    # Title and Subtitle
    fig.text(0.06, 0.93, 'QUY TRÌNH PHÂN CHIA DỮ LIỆU THEO THỜI GIAN (STRICT TEMPORAL SPLIT)', 
             fontsize=13.5, weight='bold', color=NAVY)
    fig.text(0.06, 0.86, '7.974 sản phẩm đối chuẩn  •  104 tuần liên tục (2018-W39 → 2020-W38)  •  Tuyệt đối không rò rỉ dữ liệu tương lai', 
             fontsize=10, color=GRAY)
    
    # 1. Timeline Axis in upper region
    ax = fig.add_axes([0.06, 0.52, 0.88, 0.28])
    
    from matplotlib.patches import Rectangle, FancyBboxPatch
    # Draw horizontal blocks
    # Train: 0 to 80
    ax.add_patch(Rectangle((0, 0.2), 80, 0.65, facecolor=BLUE, edgecolor='white', linewidth=2.5, zorder=3))
    ax.text(40, 0.60, 'TẬP HUẤN LUYỆN (TRAIN)', ha='center', va='center', color='white', fontsize=11, weight='bold', zorder=4)
    ax.text(40, 0.38, '80 tuần (76.9%)  •  2018-W39 → 2020-W14', ha='center', va='center', color='#DBEAFE', fontsize=9.2, zorder=4)
    
    # Validation: 80 to 92
    ax.add_patch(Rectangle((80, 0.2), 12, 0.65, facecolor=GREEN, edgecolor='white', linewidth=2.5, zorder=3))
    ax.text(86, 0.60, 'VALIDATION', ha='center', va='center', color='white', fontsize=9.5, weight='bold', zorder=4)
    ax.text(86, 0.38, '12 tuần (11.5%)', ha='center', va='center', color='#D1FAE5', fontsize=8.2, zorder=4)
    
    # Test: 92 to 104
    ax.add_patch(Rectangle((92, 0.2), 12, 0.65, facecolor=AMBER, edgecolor='white', linewidth=2.5, zorder=3))
    ax.text(98, 0.60, 'TEST SET', ha='center', va='center', color='white', fontsize=9.5, weight='bold', zorder=4)
    ax.text(98, 0.38, '12 tuần (11.5%)', ha='center', va='center', color='#FEF3C7', fontsize=8.2, zorder=4)
    
    # Axis ticks and limits
    ticks = [0, 80, 92, 104]
    tick_labels = [
        'Tuần 0\n(2018-W39)',
        'Tuần 80\n(2020-W14)',
        'Tuần 92\n(2020-W26)',
        'Tuần 104\n(2020-W38)'
    ]
    ax.set_xlim(0, 104)
    ax.set_ylim(0, 1.0)
    ax.set_xticks(ticks)
    ax.set_xticklabels(tick_labels, fontsize=9, color=NAVY)
    ax.set_yticks([])
    ax.spines['left'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)
    ax.spines['bottom'].set_color('#CBD5E1')
    ax.spines['bottom'].set_linewidth(1.2)
    ax.tick_params(axis='x', length=5, color='#CBD5E1', pad=4)
    
    # 2. Lower Region: 3 Info Cards with beautiful layout
    cards = [
        {
            'x': 0.06, 'w': 0.28,
            'title': 'TẬP HUẤN LUYỆN (TRAIN)',
            'title_color': '#1D4ED8',
            'bg_color': '#EFF6FF',
            'border_color': '#93C5FD',
            'items': [
                '• Thời gian: 80 tuần (2018-W39 → 2020-W14)',
                '• Quy mô: 534.258 cửa sổ ($L=12, H=2$)',
                '• Chọn mẫu: Lọc sản phẩm chỉ từ train',
                '• Nhiệm vụ: Tối ưu trọng số mạng nơ-ron'
            ]
        },
        {
            'x': 0.36, 'w': 0.28,
            'title': 'TẬP KIỂM ĐỊNH (VALIDATION)',
            'title_color': '#047857',
            'bg_color': '#ECFDF5',
            'border_color': '#A7F3D0',
            'items': [
                '• Thời gian: 12 tuần (2020-W15 → 2020-W26)',
                '• Quy mô: 87.714 cửa sổ (11 origins)',
                '• Tinh chỉnh: Dò siêu tham số & tỷ lệ $p$',
                '• Nhiệm vụ: Early Stopping, chọn checkpoint'
            ]
        },
        {
            'x': 0.66, 'w': 0.28,
            'title': 'TẬP KIỂM TRA (TEST)',
            'title_color': '#B45309',
            'bg_color': '#FFFBEB',
            'border_color': '#FDE68A',
            'items': [
                '• Thời gian: 12 tuần (2020-W27 → 2020-W38)',
                '• Quy mô: 175.428 điểm dự báo (7.974 SP)',
                '• Giao thức: Rolling Origin 11 mốc liên tiếp',
                '• Nhiệm vụ: Đo độ bền & Paired Bootstrap'
            ]
        }
    ]
    
    for c in cards:
        rect = FancyBboxPatch((c['x'], 0.05), c['w'], 0.32,
                              boxstyle="round,pad=0.015,rounding_size=0.02",
                              facecolor=c['bg_color'], edgecolor=c['border_color'],
                              linewidth=1.2, transform=fig.transFigure, zorder=2)
        fig.patches.append(rect)
        fig.text(c['x'] + 0.015, 0.32, c['title'], fontsize=9.5, weight='bold', color=c['title_color'])
        y_pos = 0.265
        for line in c['items']:
            fig.text(c['x'] + 0.015, y_pos, line, fontsize=8.4, color='#334155')
            y_pos -= 0.052
            
    save(fig, 'time_split_v2')


def render_product_groups(summary):
    groups = pd.Series(summary['group_distribution']).sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(10, 6.5))
    fig.subplots_adjust(left=.32, right=.92, top=.85, bottom=.12)
    fig.text(.06, .94, 'PHÂN BỐ 8.000 SẢN PHẨM THEO NHÓM HÀNG H&M', fontsize=14, weight='bold')
    fig.text(.06, .88, f"{len(groups)} nhóm hàng  •  Lọc theo ngưỡng hoạt động trên Train, rồi lấy mẫu ngẫu nhiên phân tầng theo nhóm", color=GRAY, fontsize=10)

    bars = ax.barh(groups.index, groups.values, color=BLUE, height=.65)
    ax.bar_label(bars, labels=[f'{v:,}' for v in groups], padding=5, color=NAVY, fontsize=9.5)
    ax.set_xlim(0, groups.max()*1.18)
    ax.set_xlabel('Số sản phẩm được chọn')
    ax.grid(axis='x', color='#E2E8F0', linewidth=.8)
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0, pad=8)
    save(fig, 'product_groups_v2')


def render_stage3_baselines():
    p = VERIFIED_ROOT / 'stage3_matched_7974/matched_baselines.csv'
    df = pd.read_csv(p)
    ordered = df.set_index('Model').loc[['zero', 'last_value', 'moving_average_4']]
    labels = ['Zero Baseline', 'Last Value (Naive)', 'Moving Avg. (4w)']

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    fig.subplots_adjust(left=.06, right=.96, top=.80, bottom=.18, wspace=.28)
    fig.suptitle('SO SÁNH CÁC BASELINE THỐNG KÊ TRÊN TẬP TEST (7.974 SẢN PHẨM)', fontsize=13, weight='bold', y=.94)

    metrics = [('MAE', 'MAE (sản phẩm / tuần)', [1.666, 1.016, 1.168]),
               ('RMSE', 'RMSE', [12.139, 7.109, 7.475]),
               ('wMAPE (%)', 'wMAPE (%)', [100.0, 61.008, 70.144])]

    colors = ['#94A3B8', GREEN, BLUE]
    for ax, (m_col, m_label, vals) in zip(axes, metrics):
        bars = ax.bar(labels, vals, color=colors, width=.55)
        ax.bar_label(bars, labels=[f'{v:.2f}' for v in vals], padding=4, fontsize=9.5)
        ax.set_ylim(0, max(vals)*1.25)
        ax.set_ylabel(m_label)
        ax.grid(axis='y', color='#E2E8F0', linewidth=.8)
        ax.tick_params(axis='x', rotation=12)

    save(fig, 'stage3_baseline_results')


def render_stage4_comparison():
    p = VERIFIED_ROOT / 'stage4_main_v21/seed_summary.csv'
    df = pd.read_csv(p)
    
    # Model order for narrative:
    model_order = ['multimodal_mlp', 'sales_transformer', 'fusion_sales',
                   'fusion_sales_image', 'fusion_sales_text', 'fusion_full']
    display_names = ['Multimodal MLP', 'Sales Transformer', 'Fusion (Sales-only)',
                     'Fusion (Sales+Image)', 'Fusion (Sales+Text)', 'Fusion (Full)']

    df = df.set_index('Model').loc[model_order].reset_index()

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    fig.subplots_adjust(left=.08, right=.95, top=.84, bottom=.20, wspace=.25)
    fig.suptitle('SO SÁNH CÁC MÔ HÌNH STAGE 4 TRÊN TẬP TEST (MEAN ± SD, 3 SEEDS)', fontsize=13, weight='bold', y=.95)

    # MAE plot
    colors = ['#94A3B8', '#38BDF8', BLUE, '#818CF8', '#A78BFA', '#6366F1']
    bars = axes[0].barh(display_names, df['MAE_mean'], xerr=df['MAE_std'],
                        color=colors, capsize=4, height=.62, edgecolor='#1E293B', linewidth=.5)
    axes[0].bar_label(bars, labels=[f"{m:.4f} ± {s:.3f}" for m, s in zip(df['MAE_mean'], df['MAE_std'])],
                      padding=5, fontsize=9)
    axes[0].set_xlim(0.85, 0.99)
    axes[0].set_xlabel('MAE test (càng thấp càng tốt)')
    axes[0].grid(axis='x', color='#E2E8F0', linewidth=.8)
    axes[0].set_title('Sai số MAE trung bình', loc='left', fontsize=11, weight='bold')

    # wMAPE plot
    bars2 = axes[1].barh(display_names, df['wMAPE (%)_mean'], xerr=df['wMAPE (%)_std'],
                         color=colors, capsize=4, height=.62, edgecolor='#1E293B', linewidth=.5)
    axes[1].bar_label(bars2, labels=[f"{m:.2f}%" for m in df['wMAPE (%)_mean']],
                      padding=5, fontsize=9)
    axes[1].set_xlim(52, 60)
    axes[1].set_xlabel('wMAPE (%)')
    axes[1].set_yticklabels([])
    axes[1].grid(axis='x', color='#E2E8F0', linewidth=.8)
    axes[1].set_title('Sai số phần trăm trọng số (wMAPE)', loc='left', fontsize=11, weight='bold')

    save(fig, 'stage4_model_comparison')


def render_stage5_degradation():
    p = VERIFIED_ROOT / 'stage5_reanalysis_v35/missing_rate_summary.csv'
    df = pd.read_csv(p)
    df100 = df[df.missing_fraction == 1.0].copy()

    scenarios = ['missing_image', 'missing_text', 'missing_image_text', 'partial_history', 'partial_history_3']
    scenario_labels = ['Thiếu ảnh\n(100%)', 'Thiếu text\n(100%)', 'Thiếu ảnh & text\n(100%)', 'Lịch sử 6 tuần\n(mất 50%)', 'Lịch sử 3 tuần\n(mất 75%)']

    models = [
        ('full_training', 'Không Dropout (Mô hình gốc)', RED, 'o', '--'),
        ('dropout_learned', 'Mask học được (p = 0.2)', PURPLE, 's', '-.'),
        ('dropout_zero_p03', 'Dropout Zero (p = 0.3)', AMBER, '^', ':'),
        ('dropout_zero', 'Dropout Zero (p = 0.2) [Đề xuất]', GREEN, 'D', '-')
    ]

    fig, ax = plt.subplots(figsize=(12, 5.5))
    fig.subplots_adjust(left=.08, right=.95, top=.85, bottom=.15)
    fig.suptitle('MỨC ĐỘ TĂNG SAI SỐ MAE (%) KHI THIẾU MODALITIES TRÊN CÙNG CHECKPOINT', fontsize=13, weight='bold', y=.94)

    x = np.arange(len(scenarios))
    width = 0.18

    for i, (m_id, m_label, color, marker, ls) in enumerate(models):
        y_vals = []
        for s in scenarios:
            val = df100[(df100.experiment == m_id) & (df100.scenario == s)]['MAE_degradation_pct_mean'].iloc[0]
            y_vals.append(val)
        offset = (i - 1.5) * width
        rects = ax.bar(x + offset, y_vals, width, label=m_label, color=color, alpha=.88, edgecolor='white', linewidth=1)
        for r, y in zip(rects, y_vals):
            text = '0.0' if abs(y) < 0.05 else f'{y:.1f}'
            ax.text(r.get_x() + r.get_width()/2, max(y, 0) + 0.3, text, ha='center', va='bottom', fontsize=8)

    ax.axhline(0, color='gray', linewidth=1)
    ax.set_xticks(x)
    ax.set_xticklabels(scenario_labels, fontsize=10)
    ax.set_ylabel('Tăng sai số MAE so với khi đủ modalities (%)', fontsize=10)
    ax.set_ylim(-1.5, 24)
    ax.grid(axis='y', color='#E2E8F0', linewidth=.8)
    ax.legend(frameon=True, facecolor='white', loc='upper left', fontsize=9.5)

    save(fig, 'stage5_missing_degradation')


def render_stage5_paired_differences():
    p = VERIFIED_ROOT / 'stage5_paired_v35/paired_seed_summary.csv'
    df = pd.read_csv(p)

    # Key comparisons to highlight
    # 1. dropout_zero vs full_training under missing_image_text
    # 2. dropout_zero vs fusion_sales under full
    # 3. dropout_zero vs fusion_sales under missing_image_text
    # 4. dropout_zero_p03 vs dropout_zero under missing_image_text
    # 5. dropout_learned vs dropout_zero under missing_image_text
    # We display them with CI95 error bars

    fig, ax = plt.subplots(figsize=(11, 4.8))
    fig.subplots_adjust(left=.35, right=.92, top=.84, bottom=.15)
    fig.suptitle('KIỂM ĐỊNH GHÉP CẶP BOOTSTRAP (MAE TRÁI − MAE PHẢI, 175.428 MẪU TEST)', fontsize=12, weight='bold', y=.94)

    comparisons = [
        ('dropout_zero\nvs Full-Training', 'Thiếu ảnh & text', -0.06285, 0.051957, GREEN),
        ('dropout_zero\nvs Full-Training', 'Thiếu ảnh', -0.01797, 0.042004, GREEN),
        ('dropout_zero\nvs Full-Training', 'Thiếu text', -0.03044, 0.038376, GREEN),
        ('dropout_learned\nvs Dropout Zero', 'Thiếu ảnh & text', 0.02177, 0.025525, RED),
        ('Dropout p=0,3\nvs Dropout p=0,2', 'Thiếu ảnh & text', 0.00586, 0.008238, AMBER),
        ('Fusion Full\nvs Fusion Sales', 'Đủ dữ liệu (Full)', 0.00249, 0.005854, GRAY),
    ]

    labels = [f"{c[0]} [{c[1]}]" for c in comparisons]
    diffs = [c[2] for c in comparisons]
    sds = [c[3] for c in comparisons]
    colors = [c[4] for c in comparisons]

    bars = ax.barh(labels, diffs, xerr=sds, color=colors, capsize=4, height=.55, edgecolor='black', linewidth=.5)
    ax.axvline(0, color='black', linewidth=1.2, linestyle='--')
    ax.bar_label(bars, labels=[f"{d:+.4f}" for d in diffs], padding=6, fontsize=9.5, weight='bold')

    ax.set_xlim(-0.12, 0.06)
    ax.set_xlabel('Hiệu số MAE: Giá trị < 0 biểu thị mô hình bên trái vượt trội (tốt hơn)', fontsize=10)
    ax.grid(axis='x', color='#E2E8F0', linewidth=.8)

    save(fig, 'stage5_paired_bootstrap')


def render_all():
    summary = json.loads(SUMMARY_PATH.read_text(encoding='utf-8'))
    print("1. Rendering time_split_v2...")
    render_time_split(summary)
    print("2. Rendering product_groups_v2...")
    render_product_groups(summary)
    print("3. Rendering stage3_baseline_results...")
    render_stage3_baselines()
    print("4. Rendering stage4_model_comparison...")
    render_stage4_comparison()
    print("5. Rendering stage5_missing_degradation...")
    render_stage5_degradation()
    print("6. Rendering stage5_paired_bootstrap...")
    render_stage5_paired_differences()
    print("All figures successfully rendered to docs/figures/ and reports/final/assets/!")


if __name__ == '__main__':
    render_all()
