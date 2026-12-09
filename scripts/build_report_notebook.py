"""Dựng notebook báo cáo v2: chỉ đọc lại bằng chứng đã lưu, không huấn luyện, không đọc lại test.

Đầu ra: integrations/kaggle/datn-notebook-v2/{datn-notebook.ipynb, kernel-metadata.json}
Không ghi đè notebook cũ trong integrations/kaggle/datn-notebook/.
Số liệu "báo cáo" dùng để đối chiếu được trích tự động từ các bảng trong scripts/thesis_sections/.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'integrations/kaggle/datn-notebook-v2'
BUNDLE = ROOT / 'artifacts/kaggle/report-evidence-v1'

# nhãn LaTeX -> (số bảng trong PDF, chỉ số cột đầu tiên chứa số, cột đếm dùng dấu chấm hàng nghìn)
TABLES = {
    'tab:stage3-results': (3, 1, ()),
    'tab:stage4-results': (4, 1, ()),
    'tab:horizon-metrics': (5, 1, ()),
    'tab:category-performance': (6, 1, (1,)),
    'tab:sparsity-metrics': (7, 1, (1,)),
    'tab:missing-degradation': (8, 1, ()),
    'tab:paired-bootstrap-results': (9, 3, ()),
    'tab:supp-three-models': (10, 1, ()),
    'tab:supp-active': (11, 1, ()),
    'tab:supp-bootstrap': (12, 3, ()),
    'tab:supp-attention': (13, 2, ()),
    'tab:natural-missing': (14, 1, ()),
    'tab:coldstart-test': (15, 1, ()),
    'tab:coldstart-hypotheses': (16, 1, ()),
}


def report_tables():
    """Trả về {nhãn: {number, rows: [{label, values: [chuỗi số theo thứ tự cột]}]}}."""
    text = '\n'.join((ROOT / 'scripts/thesis_sections' / name).read_text(encoding='utf-8')
                     for name in ('ch5_results.py', 'ch5b_coldstart.py'))
    found = {}
    for block in re.findall(r'\\begin\{table\}.*?\\end\{table\}', text, re.S):
        label = re.search(r'\\label\{(tab:[^}]*)\}', block).group(1)
        if label not in TABLES:
            continue
        number, first, counts = TABLES[label]
        body = block.split(r'\midrule', 1)[1].split(r'\bottomrule')[0]
        rows = []
        for line in body.split('\n'):
            cells = re.split(r'(?<!\\)&', line.strip())
            if len(cells) <= first or r'\multicolumn' in line:
                continue
            values = []
            for index in range(first, len(cells)):
                cell = cells[index].replace(r'\,', '').replace(r'\newline', ' ').replace(r'\\', ' ')
                cell = re.sub(r'CI\$[<>]0\$', 'CI', cell)   # số 0 trong nhãn "CI<0" không phải dữ liệu
                cell = re.sub(r'\\textbf|\\mathbf|\\pm|\\%|[${}]', ' ', cell)
                if index in counts:
                    cell = cell.replace('.', '')
                values += re.findall(r'[-+]?\d+(?:\.\d+)?', cell)
            name = re.sub(r'\\textbf\{|\\texttt\{|\\text\{|\\_|[{}$\\]', lambda m: '_' if m.group(0) == r'\_' else '',
                          cells[0]).strip()
            rows.append({'label': name, 'values': values})
        found[label] = {'number': number, 'rows': rows}
    missing = set(TABLES) - set(found)
    if missing:
        raise ValueError(f'Không tìm thấy bảng: {missing}')
    return found


CELLS = []


def md(text):
    CELLS.append(('markdown', text.strip('\n')))


def code(text):
    CELLS.append(('code', text.strip('\n')))


md(r'''
# Multimodal Transformer dự báo bán lẻ khi thiếu modality — notebook kết quả (v2)

Notebook **không huấn luyện, không cần GPU và không đọc lại tập test cold-start** (đã đọc đúng một lần ở version 56). Các bảng được đọc lại từ run đã hoàn tất (CSV/JSON đã kiểm hash); riêng Mục 5.6 chạy suy luận trên CPU từ checkpoint đã lưu (khoảng 15–30 phút, tắt bằng `RUN_MISSING_GAPS = False`).

| Mục | Nội dung | Báo cáo |
|---|---|---|
| 1 | Nạp và kiểm tra bằng chứng | Phụ lục |
| 2 | Dữ liệu, cohort, embedding | Chương 3–4 |
| 3 | Stage 3: baseline | 5.1, Bảng 3 |
| 4 | Stage 4: so sánh mô hình, horizon, danh mục, độ thưa | 5.2–5.6, Bảng 4–7 |
| 5 | Stage 5: thiếu modality, Dropout, bootstrap, backtest | 5.7–5.9 và 5.11, Bảng 8–9 |
| 5.6–5.9 | Phân tích bổ sung: cắt lịch sử, sản phẩm còn bán, RQ1, attention | 5.10, Bảng 10–13 |
| 6 | Cold-start | Chương 6, Bảng 15–16 |
| 7 | Đối chiếu tự động với số trong báo cáo | Bảng 3–16 |
| 8 | Kết luận, giới hạn | Chương 8 |
| 9 | Cách chạy lại thí nghiệm | Phụ lục |

Hai cohort **không so sánh trực tiếp được**: warm-start (Mục 3–5, MAE trên đơn vị bán) và cold-start (Mục 6, MAE log1p).
''')

md('## 1. Nạp và kiểm tra bằng chứng')
code(r'''
import hashlib, io, json, os, zipfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import display

EXPECTED_ARCHIVE_SHA256 = '__ARCHIVE_SHA256__'
EXPECTED_GAP_INPUTS_SHA256 = '__GAPS_SHA256__'
RUN_MISSING_GAPS = True   # Mục 5.6: chỉ suy luận từ checkpoint đã lưu, không huấn luyện


def find_bundle():
    candidates = [Path('/kaggle/input/hm-datn-report-evidence-v1'),
                  Path('/kaggle/input/datasets/alexnguyen147/hm-datn-report-evidence-v1')]
    candidates += [base / 'artifacts/kaggle/report-evidence-v1' for base in (Path.cwd(), *Path.cwd().parents)]
    for folder in candidates:
        if (folder / 'report-evidence-v1.bin').is_file():
            return folder
    raise FileNotFoundError('Chưa gắn dataset alexnguyen147/hm-datn-report-evidence-v1 '
                            '(hoặc chạy scripts/package_report_evidence.py ở máy local).')


FOLDER = find_bundle()
RAW = (FOLDER / 'report-evidence-v1.bin').read_bytes()
assert hashlib.sha256(RAW).hexdigest() == EXPECTED_ARCHIVE_SHA256, 'Bundle khác phiên bản notebook này yêu cầu'
MANIFEST = json.loads((FOLDER / 'manifest.json').read_text(encoding='utf-8'))
ARCHIVE = zipfile.ZipFile(io.BytesIO(RAW))
assert sorted(ARCHIVE.namelist()) == sorted(MANIFEST['files'])
for name, expected in MANIFEST['files'].items():
    assert hashlib.sha256(ARCHIVE.read(name)).hexdigest() == expected, f'Sai hash: {name}'
print(f'Đã kiểm hash {len(MANIFEST["files"])} tệp.')


def csv(name):
    return pd.read_csv(io.BytesIO(ARCHIVE.read(name)))


def js(name):
    return json.loads(ARCHIVE.read(name).decode('utf-8'))


COMPUTED = {}   # nhãn bảng -> danh sách giá trị từng dòng, dùng ở Mục 7
pd.set_option('display.width', 160)
plt.rcParams.update({'figure.dpi': 110, 'axes.grid': True, 'grid.alpha': 0.3})
''')

md(r'''
## 2. Dữ liệu, cohort và embedding

Tuần được chia theo thời gian; sản phẩm được chọn **chỉ bằng giai đoạn train**. Biến mục tiêu là lượng bán quan sát (không có tồn kho).
''')
code(r'''
stage1 = js('verified/input_metadata/stage1_summary.json')
display(pd.DataFrame(stage1['splits']).T.loc[['train', 'val', 'test']])
print(f"{stage1['n_candidates']:,} ứng viên -> {stage1['n_selected_articles']:,} sản phẩm; "
      f"{stage1['n_dataset_rows']:,} dòng sản phẩm-tuần; tỷ lệ tuần không bán {stage1['zero_fraction']:.1%}; "
      f"{stage1['n_missing_detail_desc']} sản phẩm thiếu mô tả.")
print('Cohort đánh giá warm-start (đủ ảnh để so sánh công bằng): 7.974 sản phẩm, 175.428 mẫu test.')
groups = pd.Series(stage1['group_distribution']).sort_values()
groups.plot.barh(figsize=(8, 4), title='Số sản phẩm theo nhóm danh mục (8.000 mã)')
plt.tight_layout(); plt.show()

emb = js('verified/input_metadata/metadata.json')
display(pd.DataFrame({'Ảnh': [emb['image_model'], emb['image_dim'], emb['image_feature']],
                      'Văn bản': [emb['text_model'], emb['text_dim'], emb['text_feature']]},
                     index=['Mô hình', 'Số chiều', 'Đặc trưng']))
''')

md('## 3. Stage 3 — baseline (Bảng 3)')
code(r'''
METRICS = ['MAE', 'RMSE', 'wMAPE (%)', 'sMAPE (%)']
matched = csv('verified/stage3_matched_7974/matched_baselines.csv').set_index('Model')
learned = csv('verified/stage3_8000/seed_summary.csv')
learned = learned[(learned.protocol == 'baseline') & (learned.scenario == 'full')].set_index('Model')

top = matched.loc[['zero', 'last_value', 'moving_average_4', 'seasonal_naive_52'], METRICS]
names = ['linear', 'lstm', 'mlp', 'multimodal_mlp', 'transformer']
bottom = learned.loc[names, [f'{m}_{s}' for m in METRICS for s in ('mean', 'std')]]
print('Khối trên — baseline xác định, cohort 7.974'); display(top.round(4))
print('Khối dưới — mô hình học, cohort 8.000, 3 seed (khác cohort, không trừ trực tiếp)'); display(bottom.round(4))
COMPUTED['tab:stage3-results'] = top.values.tolist() + bottom.values.tolist()

ax = top.loc[['zero', 'last_value', 'moving_average_4'], ['MAE', 'RMSE']].plot.bar(
    subplots=True, layout=(1, 2), figsize=(9, 3), legend=False, rot=20)
plt.tight_layout(); plt.show()
''')

code(r'''
natural = csv('stage5_natural/natural_missing_image.csv').groupby('experiment')[['MAE', 'RMSE']].agg(['mean', 'std'])
natural = natural.loc[['full_training', 'dropout_zero', 'dropout_zero_p03', 'dropout_learned']]
print('26 sản phẩm thiếu ảnh tự nhiên (quan sát bổ sung)'); display(natural.round(4))
COMPUTED['tab:natural-missing'] = natural.values.tolist()
''')

md('## 4. Stage 4 — fusion đa phương thức (Bảng 4)')
code(r'''
S4 = 'verified/stage4_main_v21/'
MODELS = ['sales_transformer', 'fusion_sales', 'fusion_sales_image', 'fusion_sales_text', 'fusion_full',
          'multimodal_mlp']
summary = csv(S4 + 'seed_summary.csv').set_index('Model')
sales = csv('verified/stage4_sales_7974/seed_summary.csv').set_index('Model')
summary = pd.concat([summary, sales.loc[sales.index.difference(summary.index)]])
columns = [f'{m}_{s}' for m in METRICS for s in ('mean', 'std')]
display(summary.loc[MODELS, columns].round(4))
COMPUTED['tab:stage4-results'] = summary.loc[MODELS, columns].values.tolist()

plt.figure(figsize=(9, 3.2))
plt.errorbar(MODELS, summary.loc[MODELS, 'MAE_mean'], summary.loc[MODELS, 'MAE_std'], fmt='o', capsize=4)
plt.title('MAE test, trung bình ± SD qua 3 seed'); plt.xticks(rotation=20); plt.tight_layout(); plt.show()

validation = csv(S4 + 'validation_results.csv')
display(validation.groupby('Model')[['best_val_MAE', 'best_epoch', 'epochs_ran', 'fit_seconds']].mean()
        .reindex(MODELS).round(3))
''')
md('### 4.1 Đường cong huấn luyện (chọn checkpoint theo validation)')
code(r'''
fig, axes = plt.subplots(2, 3, figsize=(12, 6))
for ax, model in zip(axes.flat, MODELS):
    for seed in (42, 43, 44):
        history = csv(f'{S4}checkpoints/seed{seed}/{model}_history.csv')
        ax.plot(history['epoch'], history['val_MAE'], label=f'seed {seed}')
    ax.set_title(f'{model} — val MAE')
axes.flat[0].legend(); plt.tight_layout(); plt.show()
''')
md('### 4.2 Theo horizon (Bảng 5)')
code(r'''
detail = csv(S4 + 'detailed_metrics.csv')
mean3 = detail.groupby(['group_type', 'Model', 'group_value'])[METRICS + ['n_predictions']].mean()
horizon = mean3.loc['horizon'][['MAE', 'RMSE', 'wMAPE (%)']].unstack('group_value').loc[MODELS]
horizon = horizon.swaplevel(axis=1)[[(h, m) for h in ('1', '2') for m in ('MAE', 'RMSE', 'wMAPE (%)')]]
display(horizon.round(4))
COMPUTED['tab:horizon-metrics'] = horizon.values.tolist()
''')
md('### 4.3 Theo nhóm danh mục (Bảng 6) và độ thưa (Bảng 7) — mô hình Fusion Full, trung bình 3 seed')
code(r'''
CATEGORIES = ['Garment Upper body', 'Garment Lower body', 'Garment Full body', 'Accessories', 'Underwear',
              'Shoes', 'Swimwear', 'Socks & Tights', 'Nightwear', 'Unknown', 'Bags', 'Cosmetic', 'Items',
              'Garment and Shoe care']
category = mean3.loc[('product_group_name', 'fusion_full')].loc[CATEGORIES,
                                                              ['n_predictions', 'MAE', 'RMSE', 'wMAPE (%)']]
display(category.round(4))
# Bảng 6 không in wMAPE cho Cosmetic (tổng thực tế gần 0).
COMPUTED['tab:category-performance'] = [[v for v in row if not pd.isna(v)] if name != 'Cosmetic' else list(row[:3])
                                      for name, row in zip(CATEGORIES, category.values.tolist())]

sparsity = mean3.loc[('sparsity_group', 'fusion_full')].loc[['zero_fraction<0.5', 'zero_fraction>=0.5'],
                                                          ['n_predictions', 'MAE', 'RMSE', 'wMAPE (%)']]
full = summary.loc['fusion_full']
sparsity.loc['toàn bộ test'] = [sparsity['n_predictions'].sum(), full['MAE_mean'], full['RMSE_mean'],
                                full['wMAPE (%)_mean']]
display(sparsity.round(4))
COMPUTED['tab:sparsity-metrics'] = sparsity.values.tolist()

category['MAE'].plot.bar(figsize=(11, 3.2), title='MAE theo nhóm danh mục (nhóm nhỏ biến động mạnh)')
plt.tight_layout(); plt.show()
''')

md(r'''
## 5. Stage 5 — thiếu modality

Cùng một checkpoint được đánh giá trong nhiều kịch bản thiếu dữ liệu. Tập test đã được dùng lại nhiều lần nên các so sánh ở đây là **thăm dò**.

### 5.1 Suy giảm khi huấn luyện không Dropout (Bảng 8)
''')
code(r'''
rates = csv('verified/stage5_reanalysis_v35/missing_rate_summary.csv')
at_full = rates[np.isclose(rates.missing_fraction, 1.0)].set_index(['experiment', 'scenario'])
SCENARIOS = ['missing_text', 'missing_image', 'missing_image_text', 'partial_history', 'partial_history_3']
degradation = at_full.loc['full_training'].loc[SCENARIOS, ['MAE_mean', 'MAE_degradation_pct_mean', 'RMSE_mean',
                                                          'wMAPE (%)_mean']]
base = [full['MAE_mean'], full['RMSE_mean'], full['wMAPE (%)_mean']]
display(pd.concat([pd.DataFrame([[base[0], 0.0, base[1], base[2]]], index=['full'], columns=degradation.columns),
                   degradation]).round(4))
COMPUTED['tab:missing-degradation'] = [base] + degradation.values.tolist()
''')
md('### 5.2 Bốn cách huấn luyện: MAE theo tỷ lệ sản phẩm bị thiếu và theo độ dài lịch sử')
code(r'''
NAMES = {'full_training': 'Không Dropout', 'dropout_zero': 'Dropout p=0.2 (điền 0)',
         'dropout_zero_p03': 'Dropout p=0.3 (điền 0)', 'dropout_learned': 'Dropout p=0.2 (mask học được)'}
table = at_full['MAE_degradation_pct_mean'].unstack('experiment')[list(NAMES)].rename(columns=NAMES)
print('Mức tăng MAE (%) so với đầu vào đầy đủ'); display(table.round(2))

fig, axes = plt.subplots(1, 3, figsize=(13, 3.4), sharey=True)
for ax, scenario in zip(axes, ['missing_image', 'missing_text', 'missing_image_text']):
    for experiment, label in NAMES.items():
        part = rates[(rates.experiment == experiment) & (rates.scenario == scenario)].sort_values('missing_fraction')
        ax.errorbar(part.missing_fraction, part.MAE_mean, part.MAE_std, label=label, marker='o', capsize=3)
    ax.set_title(scenario); ax.set_xlabel('tỷ lệ sản phẩm bị thiếu')
axes[0].set_ylabel('MAE test'); axes[0].legend(fontsize=8); plt.tight_layout(); plt.show()

history = {12: None, 9: 'partial_history_9', 6: 'partial_history', 3: 'partial_history_3'}
clean = rates[np.isclose(rates.missing_fraction, 0.0)].groupby('experiment').MAE_mean.first()
curve = pd.DataFrame({NAMES[e]: [clean[e] if s is None else at_full.loc[(e, s), 'MAE_mean']
                                 for s in history.values()] for e in NAMES}, index=list(history))
curve.index.name = 'số tuần lịch sử còn lại'
display(curve.round(4))
curve.sort_index().plot(marker='o', figsize=(7, 3.4), ylabel='MAE test'); plt.tight_layout(); plt.show()
''')
md('### 5.3 Ablation xác suất Dropout (validation, 1 seed — không phải test) và so với sales-only (test)')
code(r'''
display(csv('stage5_v34/validation_ablation_summary.csv')[['config', 'best_val_MAE']].round(4))
comparison = csv('stage5_v34/sales_only_comparison.csv')
display(comparison.groupby('Model')[METRICS].agg(['mean', 'std']).round(4))
''')
md('### 5.4 Paired bootstrap theo sản phẩm (Bảng 9)')
code(r'''
pairs = csv('verified/paired_evidence_v1/paired_seed_results.csv')
ROWS = [('dropout_zero', 'full_training', 'missing_image_text'), ('dropout_zero', 'full_training', 'missing_image'),
        ('dropout_zero', 'full_training', 'missing_text'), ('dropout_zero', 'full_training', 'partial_history'),
        ('dropout_learned', 'dropout_zero', 'missing_image_text'),
        ('dropout_zero_p03', 'dropout_zero', 'missing_image_text'), ('fusion_full', 'fusion_sales', 'full')]
records, computed = [], []
for left, right, scenario in ROWS:
    part = pairs[(pairs.left_model == left) & (pairs.right_model == right)
                 & (pairs.scenario == scenario)].sort_values('seed')
    assert len(part) == 3, (left, right, scenario, len(part))
    better, below, above = (part.MAE_difference < 0).sum(), (part.CI95_high < 0).sum(), (part.CI95_low > 0).sum()
    records.append({'trái': left, 'phải': right, 'kịch bản': scenario, 'hiệu MAE TB': part.MAE_difference.mean(),
                    'CI 95% từng seed': ' '.join(f'[{a:+.3f},{b:+.3f}]' for a, b in zip(part.CI95_low, part.CI95_high)),
                    'seed Δ<0': better, 'CI<0': below, 'CI>0': above})
    computed.append([part.MAE_difference.mean(), *part[['CI95_low', 'CI95_high']].values.ravel(),
                     better, 3, below, 3, above, 3])
records = pd.DataFrame(records)
display(records.round(4))
COMPUTED['tab:paired-bootstrap-results'] = computed

labels = [f"{r['trái']} − {r['phải']} | {r['kịch bản']}" for _, r in records.iterrows()]
plt.figure(figsize=(10, 4))
for i, (left, right, scenario) in enumerate(ROWS):
    part = pairs[(pairs.left_model == left) & (pairs.right_model == right)
                 & (pairs.scenario == scenario)].sort_values('seed')
    for offset, (_, row) in zip((-0.2, 0.0, 0.2), part.iterrows()):
        plt.plot([row.CI95_low, row.CI95_high], [i + offset] * 2, color='C0')
        plt.plot(row.MAE_difference, i + offset, 'o', color='C0')
plt.axvline(0, color='black', lw=1); plt.yticks(range(len(ROWS)), labels, fontsize=8); plt.gca().invert_yaxis()
plt.xlabel('hiệu MAE (âm: mô hình trái tốt hơn)'); plt.tight_layout(); plt.show()
''')
md('### 5.5 Sản phẩm thiếu ảnh thật và backtest theo thời gian')
code(r'''
natural = csv('verified/stage5_reanalysis_v35/natural_missing_image.csv')
print(f"Thiếu ảnh thật: {natural.n_articles.iloc[0]} sản phẩm, {natural.n_predictions.iloc[0]} dự báo "
      '(mẫu quá nhỏ, độ biến thiên giữa seed lớn — chỉ mô tả).')
display(natural.groupby('experiment')[['MAE', 'RMSE', 'wMAPE (%)']].agg(['mean', 'std']).round(3))

print('Backtest hồi cứu, fold 2019-W52 — PILOT: 1 seed, 3 epoch, chỉ validation, chưa có test.')
display(csv('temporal_pilot/validation_summary_from_notebook.csv'))
''')

md(r'''
### 5.6 Phân tích bổ sung — chạy từ checkpoint đã lưu

Lấp ba chỗ trống so với mô tả đề tài: sales-only khi cắt lịch sử, trọng số chú ý, và tách sản phẩm còn bán. Script `src/pipeline/evaluate_missing_gaps.py` dừng nếu không dựng lại được các số cũ (sai lệch MAE quá 0,0005). **Thăm dò:** tập test đã dùng lại; cách chia "còn bán / không bán" được đặt ra sau khi đã thấy dữ liệu test.
''')
code(r'''
import subprocess, sys

WORK = Path('/kaggle/working') if Path('/kaggle/working').is_dir() else Path.cwd() / 'results/notebook-v2-work'
GAPS_DIR = WORK / 'missing_gaps'


def dataset_dir(slug):
    root = Path(os.environ.get('DATN_INPUT_ROOT', '/kaggle/input'))
    for folder in (root / slug, root / 'datasets/alexnguyen147' / slug):
        if folder.is_dir():
            return folder
    raise FileNotFoundError(f'Chưa gắn dataset alexnguyen147/{slug}')


def run_missing_gaps():
    code_dir, stage4_dir = WORK / 'code', WORK / 'stage4'
    raw = (FOLDER / 'gaps-inputs-v1.bin').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED_GAP_INPUTS_SHA256, 'Sai phiên bản gaps-inputs'
    zipfile.ZipFile(io.BytesIO(raw)).extractall(code_dir)
    archive = zipfile.ZipFile(dataset_dir('hm-datn-stage4-v21-full-output') / 'stage4-v21-archive.bin')
    wanted = [n for n in archive.namelist() if n.endswith(('.pt', 'run_config.json', 'model_results.csv'))]
    archive.extractall(stage4_dir, members=wanted)
    command = [sys.executable, '-m', 'src.pipeline.evaluate_missing_gaps',
               '--processed-data-dir', dataset_dir('hm-stage1-v2'),
               '--embeddings-dir', dataset_dir('hm-embeddings-8k') / 'embeddings',
               '--stage4-dir', stage4_dir / '20261023T021716Z_fe0e889f',
               '--stage5-dir', dataset_dir('hm-stage5-v33-checkpoints') / 'full',
               '--stage5-p03-dir', code_dir / 'p03',
               '--reference-dir', code_dir / 'reference',
               '--output-dir', GAPS_DIR]
    process = subprocess.Popen([str(c) for c in command], cwd=code_dir, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, env={**os.environ, 'PYTHONUTF8': '1'},
                               encoding='utf-8')
    for line in process.stdout:
        print(line, end='')
    if process.wait():
        raise RuntimeError('Phân tích bổ sung thất bại, xem log ở trên')


complete = (GAPS_DIR / 'run_config.json').is_file() and json.loads(
    (GAPS_DIR / 'run_config.json').read_text(encoding='utf-8'))['status'] == 'complete'
if RUN_MISSING_GAPS and not complete:
    run_missing_gaps()
    complete = True


def gaps(name):
    # Ưu tiên kết quả vừa chạy; nếu tắt cờ thì đọc bản đã chạy ở máy local trong bundle.
    return pd.read_csv(GAPS_DIR / name) if complete else csv('missing_gaps_local/' + name)


print('Nguồn số liệu 5.6–5.9:', 'run trong notebook này' if complete else 'bản chạy local đã lưu')
if complete:
    manifest = json.loads((GAPS_DIR / 'run_config.json').read_text(encoding='utf-8'))
    print(f"Dựng lại {manifest['reproduction_checks']} số cũ, lệch lớn nhất {manifest['max_reproduction_gap']:.2e}; "
          f"{manifest['elapsed_seconds'] / 60:.1f} phút.")
    mine, local = gaps('metrics_summary.csv'), csv('missing_gaps_local/metrics_summary.csv')
    keys = ['group', 'scenario', 'model']
    both = mine.merge(local, on=keys, suffixes=('', '_local'), validate='one_to_one')
    assert len(both) == len(local)
    print(f'So với bản chạy local: lệch MAE lớn nhất {(both.MAE_mean - both.MAE_mean_local).abs().max():.2e}')
''')
md('### 5.7 Ba loại mô hình qua mọi kịch bản thiếu dữ liệu (MAE test, trung bình 3 seed)')
code(r'''
ORDER = ['full', 'missing_image', 'missing_text', 'missing_image_text', 'partial_history_9', 'partial_history',
         'partial_history_3']
SHOW = {'sales_transformer': 'Sales Transformer', 'fusion_sales': 'Fusion Sales', 'full_training': 'Đa phương thức thường',
        'dropout_zero': 'Dropout 0.2', 'dropout_zero_p03': 'Dropout 0.3', 'dropout_learned': 'Mask học được'}
summary_gaps = gaps('metrics_summary.csv')


def by_group(group):
    table = summary_gaps[summary_gaps.group == group].pivot(index='scenario', columns='model', values='MAE_mean')
    table = table.reindex(index=ORDER, columns=list(SHOW)).rename(columns=SHOW)
    # Sales-only không dùng ảnh/văn bản nên giữ nguyên MAE khi thiếu hai kênh đó.
    for name in ('Sales Transformer', 'Fusion Sales'):
        table.loc[['missing_image', 'missing_text', 'missing_image_text'], name] = table.loc['full', name]
    return table


display(by_group('all').round(4))
COMPUTED['tab:supp-three-models'] = by_group('all').values.tolist()
print('Lưu ý: sales-only không được huấn luyện với history dropout, nên so sánh khi cắt lịch sử chưa hoàn toàn công bằng.')
''')
md('### 5.8 Sản phẩm còn bán / không bán trong 12 tuần trước mốc dự báo, và bootstrap (gồm RQ1)')
code(r'''
share = summary_gaps[(summary_gaps.scenario == 'full') & (summary_gaps.model == 'dropout_zero')]
display(share[['group', 'n_predictions']].set_index('group'))
for group, title in (('active', 'Còn bán'), ('inactive', 'Không bán')):
    print(title); display(by_group(group).round(4))
COMPUTED['tab:supp-active'] = [row for group in ('active', 'inactive') for row in by_group(group).loc[
    ['full', 'missing_image_text', 'partial_history', 'partial_history_3']].values.tolist()]

paired_gaps = gaps('paired_by_seed.csv')
rows = paired_gaps.groupby(['left', 'right', 'left_scenario', 'group'], sort=False).agg(
    diff=('MAE_difference', 'mean'), seed_am=('MAE_difference', lambda x: int((x < 0).sum())),
    CI_duoi_0=('CI95_high', lambda x: int((x < 0).sum())),
    CI_tren_0=('CI95_low', lambda x: int((x > 0).sum()))).reset_index()


def pair_values(left, right, scenario, group):
    q = paired_gaps[(paired_gaps.left == left) & (paired_gaps.right == right)
                    & (paired_gaps.left_scenario == scenario) & (paired_gaps.group == group)]
    assert len(q) == 3
    return [q.MAE_difference.mean(), int((q.CI95_high < 0).sum()), 3, int((q.CI95_low > 0).sum()), 3]


COMPUTED['tab:supp-bootstrap'] = [pair_values('sales_transformer', 'last_value', 'full', g)
                                  for g in ('all', 'active', 'inactive')] + [
    pair_values(m, 'sales_transformer', c, 'all') for m in ('full_training', 'dropout_zero', 'dropout_learned')
    for c in ('full', 'missing_image_text', 'partial_history', 'partial_history_3')]
print('RQ1: Sales Transformer − Last Value (âm: Transformer tốt hơn; số seed trong 3)')
display(rows[rows.right == 'last_value'].round(4))
print('So với Sales Transformer trên toàn test')
display(rows[(rows.right == 'sales_transformer') & (rows.group == 'all')
             & rows.left.isin(['full_training', 'dropout_zero', 'dropout_learned'])].round(4))
''')
md('### 5.9 Trọng số chú ý của token CLS (Fusion Full)')
code(r'''
attention = gaps('attention_by_seed.csv')
columns = ['sales_12_tokens', 'image', 'text', 'cls']
mean = attention.groupby(['group', 'measure', 'model', 'scenario'])[columns].mean()
std = attention.groupby(['group', 'measure', 'model', 'scenario'])[columns].std()
models = ['full_training', 'dropout_zero', 'dropout_learned']
scenarios = ['full', 'missing_image_text', 'partial_history_3']
index = pd.MultiIndex.from_product([models, scenarios])
COMPUTED['tab:supp-attention'] = mean.loc[('all', 'rollout')].reindex(index).values.tolist()
print('Attention rollout (nối hai lớp), toàn test — trung bình'); display(mean.loc[('all', 'rollout')].reindex(index).round(3))
print('Độ lệch chuẩn giữa 3 seed, lớp chú ý cuối'); display(std.loc[('all', 'layer2')].reindex(index).round(3))

fig, axes = plt.subplots(1, 3, figsize=(12, 3.2), sharey=True)
for ax, model in zip(axes, models):
    mean.loc[('all', 'rollout', model)].reindex(scenarios)[['sales_12_tokens', 'image', 'text']].plot.bar(
        ax=ax, rot=20, title=SHOW[model], legend=model == models[0])
plt.tight_layout(); plt.show()
print('Trọng số chú ý chỉ mô tả mô hình nhìn vào đâu, không chứng minh kênh đó giúp giảm sai số. '
      '12 token bán hàng cộng lại, ảnh và văn bản mỗi kênh một token.')
''')

md(r'''
## 6. Cold-start — sản phẩm mới ra mắt (Chương 6)

Cohort, cách chia (theo tuần ra mắt) và chỉ số (MAE trên `log1p`) khác Mục 3–5. Giao thức và giả thuyết H1–H5 được ghi trước trong `docs/cold_start_protocol.md`.

### 6.1 Cohort
''')
code(r'''
cohort = js('cold_start/cohort_baselines/cold_start_summary.json')
rows = {split: cohort[split] for split in ('train', 'val', 'test') if split in cohort}
display(pd.DataFrame(rows).T.drop(columns='samples_per_age'))
display(pd.DataFrame({split: row['samples_per_age'] for split, row in rows.items()}))
''')
md('### 6.2 Baseline trên validation: quy tắc đơn giản, GBM, và GBM có thêm embedding')
code(r'''
def overall(frame):
    part = frame[(frame.age.astype(str) == 'all') & (frame.horizon.astype(str) == 'all')]
    return part.set_index('baseline')[['MAE_log1p', 'MAE', 'RMSE', 'bias']].sort_values('MAE_log1p')


print('Baseline không dùng ảnh/văn bản'); display(overall(csv('cold_start/cohort_baselines/baseline_results.csv')).round(4))
print('GBM huấn luyện trên mẫu embedding (khoảng 8.000 sản phẩm train, nên khác số ở bảng trên). '
      'h = lịch sử, m = metadata, *_shuffled = embedding xáo trộn')
display(overall(csv('cold_start/embedding_baselines/embedding_baseline_results.csv')).round(4))
paired = csv('cold_start/embedding_baselines/embedding_paired_differences.csv')
display(paired[paired.age_group.astype(str) == 'all'].round(4))
''')
md('### 6.3 Transformer: lần phát triển đầu (v54) và Run A chọn xác suất Dropout theo nhóm `q` (validation)')
code(r'''
def pivot(path, scenarios=('full', 'no_meta', 'no_static')):
    s = csv(path)
    table = s[s.scenario.isin(scenarios)].pivot(index='variant', columns='scenario', values='MAE_log1p')
    return table.reindex(columns=[c for c in scenarios if c in table.columns]).sort_values('full')


print('v54'); display(pivot('cold_start/transformer_v54/transformer_summary.csv').round(4))
print('Mốc GBM cùng dòng:', {k: round(v, 4) for k, v in js('cold_start/transformer_v54/gbm_reference.json').items()})
print('Run A'); display(pivot('cold_start/run_a/transformer_summary.csv').round(4))
chosen = js('cold_start/run_a/selected_variant.json')
print('Chọn:', chosen['selected_variant'], '| quy tắc:', chosen['rule'])
''')
md('### 6.4 Run B: huấn luyện trên toàn bộ train — validation và test (Bảng 15)')
code(r'''
FINAL = 'sales_meta_img_txt_gdrop30'
VARIANTS = ['last_value', 'gbm_hm', 'sales_only', 'sales_meta', 'sales_meta_dropout', 'sales_img_txt_dropout',
            'sales_meta_img_txt', FINAL]
marker = js('cold_start/run_b_test/test_evaluation_marker.json')
print('Test đã đọc một lần; variants =', len(marker['variants']), 'seeds =', marker['seeds'],
      '| fingerprint checkpoint', marker['checkpoint_fingerprint'][:16])
print('Validation'); display(pivot('cold_start/run_b_val/transformer_summary.csv').round(4))
test_table = pivot('cold_start/run_b_test/transformer_summary.csv').reindex(VARIANTS)
print('Test (đọc lại từ kết quả đã lưu)'); display(test_table.round(4))
# Ô "--" của Bảng 15: kênh mô hình không dùng, nên không in.
SHOWN = {'last_value': ['full'], 'gbm_hm': ['full'], 'sales_only': ['full'],
         'sales_img_txt_dropout': ['full', 'no_static']}
COMPUTED['tab:coldstart-test'] = [[test_table.loc[v, s] for s in SHOWN.get(v, ['full', 'no_meta', 'no_static'])]
                                  for v in VARIANTS]
''')
md('### 6.5 Giả thuyết H1–H5 (Bảng 16) — tính lại từ kết quả từng seed')
code(r'''
raw = {split: csv(f'cold_start/{folder}/transformer_results.csv').astype({'age': str})
       for split, folder in (('val', 'run_b_val'), ('test', 'run_b_test'))}


def values(split, variant, scenario, age):
    frame = raw[split]
    part = frame[(frame.variant == variant) & (frame.scenario == scenario) & (frame.age == age)]
    assert len(part) == 5, (split, variant, scenario, age, len(part))
    return part.set_index('seed').MAE_log1p.sort_index()


# (tên, A, kịch bản A, B, kịch bản B, độ tuổi, ngưỡng: đạt khi hiệu A-B <= ngưỡng)
HYPOTHESES = [('H1', 'sales_meta', 'full', 'sales_only', 'full', 'all', 0.0),
              ('H1 tuổi 1', 'sales_meta', 'full', 'sales_only', 'full', '1', 0.0),
              ('H2', FINAL, 'full', 'sales_meta', 'full', 'all', 0.003),
              ('H3', FINAL, 'no_meta', 'sales_only', 'full', 'all', 0.0),
              ('H4', FINAL, 'no_static', 'sales_only', 'full', 'all', 0.005),
              ('H5', FINAL, 'full', 'sales_meta_img_txt', 'full', 'all', 0.003)]
records, computed = [], []
for name, a, scenario_a, b, scenario_b, age, threshold in HYPOTHESES:
    record, numbers = {'giả thuyết': name, 'A': f'{a} ({scenario_a})', 'B': b, 'ngưỡng': threshold}, []
    for split in ('val', 'test'):
        diff = values(split, a, scenario_a, age) - values(split, b, scenario_b, age)
        wins = int((diff < 0).sum())
        record[split] = f'{diff.mean():+.4f} ({wins}/5)'
        record[f'{split} đạt'] = bool(diff.mean() <= threshold)
        numbers += [diff.mean(), wins, 5]
    records.append(record); computed.append(numbers)
display(pd.DataFrame(records))
COMPUTED['tab:coldstart-hypotheses'] = computed

diff = values('test', FINAL, 'no_meta', 'all') - values('test', 'sales_meta_dropout', 'no_meta', 'all')
print(f'H3 so thêm với sales_meta_dropout (test): {diff.mean():+.4f} ({int((diff < 0).sum())}/5)')
print('Khoảng tin cậy bootstrap theo sản phẩm (test):')
ci = csv('cold_start/run_b_test/test_paired_differences.csv')
display(ci[ci.age_group.astype(str) == 'all'][['A', 'B', 'scenario', 'mean_difference', 'CI95_low', 'CI95_high',
                                             'seeds_where_A_better']].round(4))
''')
md('### 6.6 Theo độ tuổi sản phẩm (test)')
code(r'''
frame = raw['test'][raw['test'].age != 'all']
fig, axes = plt.subplots(1, 3, figsize=(13, 3.6), sharey=True)
for ax, scenario in zip(axes, ['full', 'no_meta', 'no_static']):
    # gbm_hm cần metadata và không được đánh giá khi thiếu kênh, nên chỉ có ở hình "full".
    for variant in ['sales_only', 'sales_meta', FINAL] + (['gbm_hm'] if scenario == 'full' else []):
        use = 'full' if variant == 'sales_only' else scenario
        part = frame[(frame.variant == variant) & (frame.scenario == use)]
        curve = part.groupby(part.age.astype(int)).MAE_log1p.mean()
        ax.plot(curve.index, curve.values, marker='o', label=variant)
    ax.set_title(scenario); ax.set_xlabel('tuổi sản phẩm (tuần)')
axes[0].set_ylabel('MAE log1p'); axes[0].legend(fontsize=8); plt.tight_layout(); plt.show()
print('sales_only không dùng kênh tĩnh nên giữ cùng một đường ở cả ba hình.')
''')

md(r'''
## 7. Đối chiếu tự động với báo cáo

Số "báo cáo" được trích từ mã LaTeX của Bảng 3–16 lúc dựng notebook. Một ô lệch khi chênh quá nửa đơn vị chữ số cuối được in. Bảng này không tự sửa gì; ô lệch cần được xem lại trong báo cáo.
''')
code(r'''
REPORT = json.loads(r"""__REPORT_TABLES__""")
status, mismatches = [], []
for label, table in REPORT.items():
    got_rows = COMPUTED[label]
    assert len(got_rows) == len(table['rows']), (label, len(got_rows), len(table['rows']))
    cells = bad = 0
    for row, got in zip(table['rows'], got_rows):
        assert len(row['values']) == len(got), (label, row['label'], row['values'], got)
        for position, (text, value) in enumerate(zip(row['values'], got), 1):
            decimals = len(text.split('.')[1]) if '.' in text else 0
            cells += 1
            if not abs(float(text) - value) <= 0.5 * 10 ** -decimals + 1e-9:
                bad += 1
                mismatches.append({'Bảng': table['number'], 'dòng': row['label'], 'số thứ': position,
                                   'báo cáo': text, 'artifact': f'{value:.{decimals}f}'})
    status.append({'Bảng': table['number'], 'số ô': cells, 'ô lệch': bad})
display(pd.DataFrame(status).sort_values('Bảng').set_index('Bảng'))
if mismatches:
    with pd.option_context('display.max_rows', None):
        display(pd.DataFrame(mismatches))
else:
    print('Mọi ô khớp artifact.')
''')

md(r'''
## 8. Kết luận và giới hạn

| Câu hỏi | Trả lời | Mức chắc chắn |
|---|---|---|
| RQ1: Transformer so với baseline | MAE thấp hơn Last Value và Moving Average 4 | Đúng về hướng. Bootstrap bổ sung (5.8) so với Last Value: CI dưới 0 ở 1/3 seed trên toàn test, 3/3 seed trên nhóm còn bán |
| RQ2: ảnh/văn bản trên warm-start | Không cải thiện MAE so với sales-only (Sales Dominance) | Kết quả âm |
| RQ3: chịu thiếu dữ liệu | Dropout p=0.2 giảm mức tăng MAE khi mất ảnh và text; p=0.3 và mask học được không thắng ổn định p=0.2 | Thăm dò: CI loại trừ 0 ở 2/3 seed, test đã dùng lại |
| Cold-start | Metadata có ích rõ; Dropout theo nhóm giữ lợi thế so với sales-only khi mất metadata; ảnh/văn bản không thêm gì khi đã có metadata; không thắng ổn định GBM | Test đọc một lần; chưa tách được vai trò của lượng dữ liệu train |

**Phân tích bổ sung (Mục 5.6–5.9 ở đây, mục 5.10 trong báo cáo; thăm dò):** mô hình đa phương thức thường kém sales-only khi cắt lịch sử; Dropout đưa mô hình về ngang sales-only khi mất ảnh/văn bản chứ không vượt; trọng số chú ý không chuyển rõ sang kênh còn lại khi mất dữ liệu.

**Giới hạn:** lượng bán quan sát (không có tồn kho); cohort warm-start không đại diện cho mọi sản phẩm; L=12, H=2; embedding đóng băng; test warm-start đã dùng lại; backtest theo thời gian mới ở mức pilot; chưa có holdout độc lập.
''')
md(r'''
## 9. Cách chạy lại thí nghiệm

Notebook này cố ý không chứa nhánh huấn luyện. Mã huấn luyện nằm trong `src/` và `scripts/`; bản notebook đầy đủ các bước chạy vẫn còn trong lịch sử version của kernel (version 56 trở về trước) và trong `integrations/kaggle/datn-notebook/`.

| Giai đoạn | Điểm vào | Lần chạy nguồn |
|---|---|---|
| Stage 1–2 | `src/data/`, `src/features/extract_embeddings.py` | dataset `hm-stage1-v2`, `hm-embeddings-8k` |
| Stage 3–4 | `src/utils/trainer.py` | Stage 4 v21 |
| Stage 5 | notebook `notebooks/05_missing_modalities.ipynb` | v34, v35 |
| Cold-start | `docs/cold_start_protocol.md` | v53–v56 |

**Không** chạy lại bước đánh giá test cold-start. Muốn kiểm tra ý tưởng mới trên cold-start thì dùng validation, hoặc một khoảng thời gian chưa từng đọc.

Nguồn từng tệp trong bundle: xem cell dưới.
''')
code(r'''
display(pd.DataFrame({'tệp trong bundle': list(MANIFEST['sources']), 'nguồn': list(MANIFEST['sources'].values())})
        .assign(nhóm=lambda d: d['tệp trong bundle'].str.rsplit('/', n=1).str[0])
        .groupby('nhóm').size().rename('số tệp').to_frame())
''')


def main():
    bundle = json.loads((BUNDLE / 'manifest.json').read_text(encoding='utf-8'))
    report = json.dumps(report_tables(), ensure_ascii=False)
    cells = []
    for number, (kind, source) in enumerate(CELLS):
        source = source.replace('__ARCHIVE_SHA256__', bundle['archive_sha256']).replace(
            '__GAPS_SHA256__', bundle['gap_inputs_sha256']).replace('__REPORT_TABLES__', report)
        cell = {'cell_type': kind, 'id': f'v2-{number:02d}', 'metadata': {}, 'source': source.splitlines(keepends=True)}
        if kind == 'code':
            cell.update(execution_count=None, outputs=[])
        cells.append(cell)
    OUT.mkdir(parents=True, exist_ok=True)
    notebook = {'cells': cells, 'nbformat': 4, 'nbformat_minor': 5, 'metadata': {
        'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
        'language_info': {'name': 'python'}}}
    (OUT / 'datn-notebook.ipynb').write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + '\n',
                                           encoding='utf-8')
    old = json.loads((ROOT / 'integrations/kaggle/datn-notebook/kernel-metadata.json').read_text(encoding='utf-8'))
    old.update(enable_gpu=False, enable_internet=False, competition_sources=[],
               dataset_sources=['alexnguyen147/' + name for name in (
                   'hm-datn-report-evidence-v1', 'hm-stage1-v2', 'hm-embeddings-8k',
                   'hm-datn-stage4-v21-full-output', 'hm-stage5-v33-checkpoints')])
    (OUT / 'kernel-metadata.json').write_text(json.dumps(old, indent=2) + '\n', encoding='utf-8')
    print(f'{len(cells)} cell -> {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
