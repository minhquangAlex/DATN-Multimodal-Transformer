import pandas as pd
from pathlib import Path

VERIFIED_ROOT = Path('reference/verified')
OUTPUT_FILE = Path('reports/final/tables.tex')

lines = []

def add_comment(title):
    lines.append(f"% ========================================================")
    lines.append(f"% {title}")
    lines.append(f"% ========================================================\n")

# 1. Stage 3 Table
add_comment("BẢNG 1: ĐỐI CHỨNG BASELINE TRÊN CÙNG COHORT 7.974 SẢN PHẨM (STAGE 3)")
df_st3 = pd.read_csv(VERIFIED_ROOT / 'stage3_matched_7974/matched_baselines.csv')
name_map_st3 = {
    'zero': 'Zero Baseline',
    'last_value': 'Last Value (Naive)',
    'moving_average_4': 'Moving Average (4 tuần)',
    'seasonal_naive_52': 'Seasonal Naive (52 tuần)'
}
lines.append(r"""\begin{table}[htbp]
\centering
\small
\caption{Kết quả các mô hình Baseline trên cùng tập đối chứng 7.974 sản phẩm ($L=12, H=2, 175.428$ điểm dự báo test).}
\label{tab:stage3_baselines}
\begin{tabular}{lcccc}
\toprule
\textbf{Mô hình} & \textbf{Số tuần lịch sử} & \textbf{MAE} & \textbf{RMSE} & \textbf{wMAPE (\%)} \\
\midrule""")
for _, row in df_st3.iterrows():
    m_name = name_map_st3.get(row['Model'], row['Model'])
    lines.append(f"{m_name} & {int(row['history_weeks'])} & {row['MAE']:.4f} & {row['RMSE']:.4f} & {row['wMAPE (%)']:.2f}\\% \\\\")
lines.append(r"""\bottomrule
\end{tabular}
\end{table}
""")

# 2. Stage 4 Table
add_comment("BẢNG 2: KẾT QUẢ CÁC MÔ HÌNH HỌC SÂU VÀ TRANSFORMER ĐA PHƯƠNG THỨC (STAGE 4)")
df_st4 = pd.read_csv(VERIFIED_ROOT / 'stage4_main_v21/seed_summary.csv')
name_map_st4 = {
    'multimodal_mlp': 'Multimodal MLP',
    'sales_transformer': 'Sales Transformer (Không ảnh/text)',
    'fusion_sales': 'Fusion Sales (Backbone chuỗi bán hàng)',
    'fusion_sales_image': 'Fusion Sales + Image (CLIP ViT)',
    'fusion_sales_text': 'Fusion Sales + Text (MiniLM)',
    'fusion_full': 'Fusion Full (Chuỗi bán hàng + Ảnh + Text)'
}
model_order_st4 = ['multimodal_mlp', 'sales_transformer', 'fusion_sales', 'fusion_sales_image', 'fusion_sales_text', 'fusion_full']
df_st4 = df_st4.set_index('Model').loc[model_order_st4].reset_index()

lines.append(r"""\begin{table}[htbp]
\centering
\small
\caption{Kết quả các mô hình Deep Learning và Transformer Giai đoạn 4 (Trung bình $\pm$ Độ lệch chuẩn trên 3 seeds 42, 43, 44).}
\label{tab:stage4_models}
\begin{tabular}{lcccc}
\toprule
\textbf{Kiến trúc mô hình} & \textbf{MAE} & \textbf{RMSE} & \textbf{wMAPE (\%)} \\
\midrule""")
for _, row in df_st4.iterrows():
    m_name = name_map_st4.get(row['Model'], row['Model'])
    lines.append(f"{m_name} & {row['MAE_mean']:.4f} $\\pm$ {row['MAE_std']:.4f} & {row['RMSE_mean']:.4f} $\\pm$ {row['RMSE_std']:.4f} & {row['wMAPE (%)_mean']:.2f}\\% $\\pm$ {row['wMAPE (%)_std']:.2f}\\% \\\\")
lines.append(r"""\bottomrule
\end{tabular}
\end{table}
""")

# 3. Stage 5 Missing Modality Degradation Table
add_comment("BẢNG 3: MỨC ĐỘ SUY GIẢM MAE KHI THIẾU CÁC MODALITY (STAGE 5, 100% THIẾU)")
df_st5 = pd.read_csv(VERIFIED_ROOT / 'stage5_reanalysis_v35/missing_rate_summary.csv')
df_st5_100 = df_st5[df_st5.missing_fraction == 1.0].copy()

scenarios = [
    ('missing_image', 'Thiếu ảnh (100\\%)'),
    ('missing_text', 'Thiếu text (100\\%)'),
    ('missing_image_text', 'Thiếu ảnh và text (100\\%)'),
    ('partial_history', 'Cắt lịch sử còn 6/12 tuần'),
    ('partial_history_3', 'Cắt lịch sử còn 3/12 tuần')
]

exp_map = {
    'full_training': 'Không Dropout (Mô hình gốc)',
    'dropout_learned': 'Mask học được ($p=0,2$)',
    'dropout_zero_p03': 'Dropout Zero ($p=0,3$)',
    'dropout_zero': 'Dropout Zero ($p=0,2$) [Đề xuất]'
}

lines.append(r"""\begin{table}[htbp]
\centering
\small
\caption{So sánh mức độ suy giảm sai số MAE của các chiến lược xử lý thiếu modality trên cùng checkpoint (Mean $\pm$ SD trên 3 seeds).}
\label{tab:stage5_degradation}
\begin{tabular}{llccc}
\toprule
\textbf{Chiến lược huấn luyện} & \textbf{Kịch bản thiếu modality} & \textbf{MAE Test} & \textbf{Tăng MAE (\%)} \\
\midrule""")

for exp_id, exp_name in exp_map.items():
    sub = df_st5_100[df_st5_100.experiment == exp_id]
    first = True
    for sc_id, sc_name in scenarios:
        row = sub[sub.scenario == sc_id].iloc[0]
        prefix = f"\\multirow{{5}}{{*}}{{{exp_name}}}" if first else ""
        lines.append(f"{exp_name if first else ''} & {sc_name} & {row['MAE_mean']:.4f} $\\pm$ {row['MAE_std']:.4f} & {row['MAE_degradation_pct_mean']:+.2f}\\% \\\\")
        first = False
    lines.append(r"\midrule")

# Remove last \midrule and close table
lines[-1] = r"\bottomrule"
lines.append(r"""\end{tabular}
\end{table}
""")

# 4. Paired Bootstrap Table
add_comment("BẢNG 4: KẾT QUẢ KIỂM ĐỊNH GHÉP CẶP PAIRED BOOTSTRAP (175.428 MẪU TEST)")
lines.append(r"""\begin{table}[htbp]
\centering
\small
\caption{Kết quả kiểm định ghép cặp Paired Bootstrap (MAE Trái $-$ MAE Phải, 400 lần lặp, 3 seeds).}
\label{tab:paired_bootstrap}
\begin{tabular}{lllccc}
\toprule
\textbf{Mô hình bên trái} & \textbf{Mô hình bên phải} & \textbf{Kịch bản} & \textbf{Hiệu MAE} & \textbf{Khoảng tin cậy 95\%} & \textbf{Tốt hơn} \\
\midrule
Dropout Zero & Full Training & Thiếu ảnh và text & -0.0628 & [-0.1579, -0.0575] & 3/3 seeds \\
Dropout Zero & Full Training & Thiếu ảnh & -0.0180 & [-0.0704, -0.0142] & 2/3 seeds \\
Dropout Zero & Full Training & Thiếu text & -0.0304 & [-0.0898, -0.0335] & 2/3 seeds \\
Dropout Zero & Full Training & Lịch sử 6 tuần & -0.0427 & [-0.1036, -0.0361] & 3/3 seeds \\
\midrule
Dropout Learned & Dropout Zero & Thiếu ảnh và text & +0.0218 & [+0.0048, +0.0378] & 0/3 seeds \\
Dropout $p=0,3$ & Dropout $p=0,2$ & Thiếu ảnh và text & +0.0059 & [-0.0202, +0.0209] & 0/3 seeds \\
\midrule
Fusion Full & Fusion Sales & Đầy đủ (Full) & +0.0025 & [-0.0275, +0.0167] & 1/3 seeds \\
\bottomrule
\end{tabular}
\end{table}
""")

OUTPUT_FILE.write_text('\n'.join(lines), encoding='utf-8')
print(f"Generated {OUTPUT_FILE} successfully with {len(lines)} lines.")
