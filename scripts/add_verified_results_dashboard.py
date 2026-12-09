"""Insert reproducible read-only result tables into the combined Kaggle notebook."""
from pathlib import Path

import nbformat


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT/'integrations/kaggle/datn-notebook/datn-notebook.ipynb'

STAGE3_MARKDOWN = """### Đối chứng trên cùng 7.974 sản phẩm (đã kiểm chứng)

Bảng Giai đoạn 3 ở trên dùng **8.000** sản phẩm. Bảng dưới đọc lại bốn baseline cố định trên **đúng 7.974 sản phẩm và các cửa sổ test** của Giai đoạn 4–5; không huấn luyện lại và không tiêu tốn GPU. Seasonal naive dùng giá trị của 52 tuần trước nên có nhiều thông tin lịch sử hơn các mô hình dùng L=12; chỉ là mốc tham khảo riêng. Các bảng trong mục tổng kết phía dưới ghi rõ nguồn và hash."""

STAGE3_CODE = """from pathlib import Path
import hashlib, json
import pandas as pd
from IPython.display import display

VERIFIED_ROOT = CODE_ROOT/'reference/verified'
VERIFIED_MANIFEST = json.loads((VERIFIED_ROOT/'manifest.json').read_text(encoding='utf-8'))
for relative, expected in VERIFIED_MANIFEST['files'].items():
    path = CODE_ROOT/relative
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Reference file missing or changed: {path}')

def verified_run(label):
    folder = VERIFIED_ROOT/label
    config = json.loads((folder/'run_config.json').read_text(encoding='utf-8'))
    if config.get('status') != 'complete':
        raise ValueError(f'Incomplete result: {label}')
    if config.get('data_hashes') and config['data_hashes'] != VERIFIED_MANIFEST['stage1_hashes']:
        raise ValueError(f'Stage 1 mismatch: {label}')
    return folder, config

matched_folder, matched_config = verified_run('stage3_matched_7974')
matched = pd.read_csv(matched_folder/'matched_baselines.csv')
print('Tập test chung:', matched_config['article_count'], 'sản phẩm;',
      matched_config['split_summary']['test']['origins'], 'cửa sổ gốc;',
      'cohort SHA256:', matched_config['complete_article_ids_sha256'])
display(matched[['Model','history_weeks','MAE','RMSE','wMAPE (%)','n_predictions']].round(3))
"""

SUMMARY_MARKDOWN = """# Tổng kết kết quả đã kiểm chứng từ Giai đoạn 1–5

Các bảng sau **đọc artifact đã lưu**, không kích hoạt huấn luyện. CSV và manifest được đóng trong dataset source kèm SHA256; code kiểm tra hash trước khi vẽ. MAE/RMSE tính bằng số lượng bán gốc; wMAPE là phần trăm. Run Giai đoạn 3 gốc dùng 8.000 sản phẩm, chỉ làm mốc bối cảnh. Các phép so sánh chính bên dưới dùng cùng 7.974 sản phẩm, L=12, H=2 và cùng cửa sổ test. Sáu mô hình Stage 4 dùng archive gốc version 21 do người dùng cung cấp, gồm CSV test và 18 checkpoint; kết quả robustness có manifest phục hồi riêng từ version 25–26. Không chọn thêm cấu hình bằng test sau khi xem các bảng này."""

SUMMARY_CODE = """import matplotlib.pyplot as plt
import numpy as np

sales_folder, sales_config = verified_run('stage4_sales_7974')
training_folder, training_config = verified_run('stage5_training_v35')
rate_folder, rate_config = verified_run('stage5_reanalysis_v35')
paired_folder, paired_config = verified_run('stage5_paired_v35')
cohort_sha = matched_config['complete_article_ids_sha256']
for name, config in [('sales', sales_config), ('training', training_config), ('reanalysis', rate_config)]:
    if config.get('complete_article_ids_sha256') != cohort_sha:
        raise ValueError(f'Cohort mismatch: {name}')
if paired_config.get('cohort_sha256') != cohort_sha:
    raise ValueError('Paired comparison cohort mismatch')

sales = pd.read_csv(sales_folder/'seed_summary.csv')
rates = pd.read_csv(rate_folder/'missing_rate_summary.csv')
paired = pd.read_csv(paired_folder/'paired_seed_summary.csv')
recovery_folder = VERIFIED_ROOT/'stage4_robustness_recovered'
recovery = json.loads((recovery_folder/'recovery_manifest.json').read_text(encoding='utf-8'))
if (recovery.get('status') != 'recovered_complete' or recovery.get('seeds') != [42, 43, 44]
        or recovery['provenance']['data_hashes'] != VERIFIED_MANIFEST['stage1_hashes']
        or recovery['provenance']['complete_article_ids_sha256'] != cohort_sha):
    raise ValueError('Stage 4 recovery provenance mismatch')
stage4 = pd.read_csv(recovery_folder/'robustness_summary.csv')
if set(stage4.scenario) != {'full','missing_image','missing_text','missing_image_text','partial_history'}:
    raise ValueError('Stage 4 recovery scenarios incomplete')
v21_folder, v21_config = verified_run('stage4_main_v21')
v21_manifest = json.loads((v21_folder/'archive_manifest.json').read_text(encoding='utf-8'))
v21 = pd.read_csv(v21_folder/'seed_summary.csv')
v21_tests = pd.read_csv(v21_folder/'model_results.csv')
if (v21_manifest['status'] != 'complete_verified' or len(v21) != 6 or len(v21_tests) != 18
        or v21_config['complete_article_ids_sha256'] != cohort_sha):
    raise ValueError('Stage 4 version 21 original archive incomplete')
print('Sáu mô hình Stage 4: archive gốc version 21; 18 dòng test, 18 checkpoint; SHA256:',
      v21_manifest['archive_sha256'])
display(v21[['Model','MAE_mean','MAE_std','RMSE_mean','wMAPE (%)_mean']].round(4))
print('Robustness Stage 4: phục hồi từ version 25 (seed 42) và 26 (seed 43–44); '
      'được kiểm định cùng cohort với archive gốc version 21.')
display(stage4[['scenario','MAE_mean','MAE_std','MAE_degradation_pct_mean']].round(4))

rows = []
for model in ('fusion_sales', 'sales_transformer'):
    row = sales.loc[sales.Model.eq(model)].iloc[0]
    rows.append({'Mô hình': model, 'Nguồn': 'v34, 3 seed', 'MAE': row['MAE_mean'],
                 'SD': row['MAE_std'], 'RMSE': row['RMSE_mean'], 'wMAPE (%)': row['wMAPE (%)_mean']})
for model, label in [('full_training','Không dropout, v33'),
                     ('dropout_zero','Dropout p=0,2, v33'),
                     ('dropout_zero_p03','Dropout p=0,3, v35')]:
    row = rates.loc[(rates.experiment.eq(model)) & (rates.scenario.eq('missing_image'))
                    & (rates.missing_fraction.eq(0.0))].iloc[0]
    rows.append({'Mô hình': label, 'Nguồn': '3 seed, reanalysis v35', 'MAE': row['MAE_mean'],
                 'SD': row['MAE_std'], 'RMSE': row['RMSE_mean'], 'wMAPE (%)': row['wMAPE (%)_mean']})
comparison = pd.DataFrame(rows)
display(comparison.round(4))

scenario_labels = {'missing_image':'Thiếu ảnh', 'missing_text':'Thiếu text',
                   'missing_image_text':'Thiếu ảnh và text',
                   'partial_history':'Còn 6/12 tuần'}
st5_rows = []
for model, label in [('full_training','Không dropout'),
                     ('dropout_zero','Dropout p=0,2'),
                     ('dropout_zero_p03','Dropout p=0,3'),
                     ('dropout_learned','Mask học được p=0,2')]:
    for scenario, scenario_label in scenario_labels.items():
        row = rates.loc[(rates.experiment.eq(model)) & (rates.scenario.eq(scenario))
                        & (rates.missing_fraction.eq(1.0))].iloc[0]
        if row['MAE_count'] != 3:
            raise ValueError(f'Expected three seeds: {model}, {scenario}')
        st5_rows.append({'Cấu hình': label, 'Kịch bản': scenario_label,
                         'MAE': row['MAE_mean'], 'SD': row['MAE_std'],
                         'Tăng MAE (%)': row['MAE_degradation_pct_mean']})
display(pd.DataFrame(st5_rows).round(4))

scenarios = ['missing_image','missing_text','missing_image_text','partial_history']
scenario_names = ['Thiếu ảnh','Thiếu text','Thiếu cả hai','Giữ 6/12 tuần']
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
axes[0].barh(comparison['Mô hình'], comparison['MAE'], xerr=comparison['SD'],
             color=['#1f77b4','#4c9ed9','#7c7c7c','#31a354','#756bb1'], capsize=3)
axes[0].set_xlabel('MAE test (sản phẩm/tuần)')
axes[0].set_title('Cùng tập 7.974 sản phẩm')
for model, label in [('full_training','Không dropout'),('dropout_zero','Dropout p=0,2'),
                     ('dropout_zero_p03','Dropout p=0,3')]:
    values = [rates.loc[(rates.experiment.eq(model)) & (rates.scenario.eq(s))
                       & (rates.missing_fraction.eq(1.0)), 'MAE_degradation_pct_mean'].iloc[0]
              for s in scenarios]
    axes[1].plot(scenario_names, values, marker='o', label=label)
axes[1].axhline(0, color='gray', linewidth=.8)
axes[1].set_ylabel('Tăng MAE so với đủ đầu vào (%)')
axes[1].set_title('Che toàn bộ modality, cùng checkpoint')
axes[1].tick_params(axis='x', rotation=22)
axes[1].legend(fontsize=8)
fig.tight_layout()
plt.show()

print('Kết luận được hỗ trợ: dropout giảm tác hại khi thiếu modality; '
      'fusion đầy đủ chưa vượt sales-only theo MAE trung bình.')
print('p=0,3 là ablation bổ sung, chưa cho thấy ưu thế ổn định trước p=0,2. '
      'Protocol: che modality trên cùng checkpoint đã chọn bằng validation; không huấn luyện lại cho từng kịch bản.')
print('Giới hạn: test đã được dùng qua nhiều lượt; đây không phải xác nhận trên test mới. '
      'Seasonal naive dùng lịch sử 52 tuần.')
"""

READINESS_MARKDOWN = """## Điều kiện chuyển sang Giai đoạn 6

| Giai đoạn | Bằng chứng hiện có | Điều cần ghi rõ trong báo cáo |
|:--|:--|:--|
| 1. Dữ liệu | Stage 1 v2 chọn 8.000 sản phẩm từ giai đoạn train, tạo chuỗi tuần và chia thời gian. | Kế hoạch ban đầu nêu khoảng 10.000–15.000 sản phẩm. Quy mô thực nghiệm hiện tại là 8.000; mở rộng mẫu sẽ cần tạo lại embedding và huấn luyện các mô hình phụ thuộc. |
| 2. Embedding | Đã kiểm định vector ảnh/văn bản; 7.974 sản phẩm có đủ hai nguồn để so sánh mô hình. | Nêu rõ 26 sản phẩm không có ảnh thật và cách xác định tập 7.974 sản phẩm. |
| 3. Baseline | Run Giai đoạn 3 trên 8.000 sản phẩm hoàn tất; baseline cố định được tính thêm trên đúng 7.974 sản phẩm. | Chỉ so trực tiếp MAE của các mô hình trên cùng tập 7.974 sản phẩm, cùng split, cửa sổ và metric. Seasonal naive dùng lịch sử 52 tuần nên cần chú thích riêng. |
| 4. Transformer đa phương thức | Archive gốc v21 có bảng sáu mô hình × ba seed, CSV test, 18 checkpoint, 18 tệp dự báo và lịch sử học; robustness ba seed có manifest phục hồi v25–26. | Fusion đầy đủ chưa cho thấy MAE tốt hơn `fusion_sales`: khoảng 0,9270 so với 0,9245. Kết quả robustness lấy từ run v25–26 riêng. |
| 5. Thiếu modality | Có đánh giá thiếu ảnh, text, cả hai, lịch sử ngắn và huấn luyện modality dropout. | Dropout giảm suy giảm khi thiếu dữ liệu; p=0,3 chưa chứng minh hơn p=0,2. Báo cáo rõ protocol che cùng checkpoint và độ lệch giữa seed. |

**Đóng băng bằng chứng để viết Giai đoạn 6:** dùng đúng CSV, `run_config.json`, hash dữ liệu, checkpoint và phiên bản notebook của các run `complete`; riêng robustness Stage 4 dùng `recovery_manifest.json` và hai nguồn version 25–26. Archive gốc version 21 có manifest SHA256 cho từng tệp và được đính kèm ở Kaggle dưới dạng dataset riêng tư; bảng/hình tham chiếu được đóng trong `reference/verified/manifest.json`. Số liệu này là kết quả cũ được hiển thị lại, không phải kết quả huấn luyện mới của version notebook hiện tại.

**Giới hạn đánh giá:** tập test đã được xem trong nhiều lượt phân tích và chọn hướng tiếp theo. Do đó, kết quả hiện tại hỗ trợ báo cáo tiến độ và kết luận có điều kiện, chưa phải xác nhận độc lập cuối cùng. Nếu cần khẳng định mạnh hơn, phải định trước cấu hình và đánh giá trên một tập giữ lại mới hoặc một quy trình kiểm định thời gian mới. Không chọn thêm cấu hình dựa trên cùng tập test."""

PAIRED_MARKDOWN = """## Phân tích ghép cặp bổ sung trên test đã dùng

Cell này so sánh dự báo gốc của Stage 4 version 21 và Stage 5 version 35 trên đúng khóa `article_id × forecast_origin × horizon`. Giá trị **MAE trái − MAE phải** âm nghĩa là mô hình bên trái tốt hơn. Khoảng tin cậy 95% được tính riêng từng seed bằng lấy mẫu lại sản phẩm và khối hai mốc dự báo liên tiếp; độ lệch chuẩn giữa ba seed được báo riêng. Các khoảng tin cậy này chỉ mô tả độ bất định trên tập test lịch sử đã xem, **không phải kiểm định độc lập cuối cùng**. Nguồn dự báo và cấu hình phải khớp hash trước khi tính."""

PAIRED_CODE = """from src.pipeline.evaluate_paired_evidence import evaluate_paired_evidence
import zipfile

PAIRED_REFERENCE, paired_reference_config = verified_run('paired_evidence_v1')
input_manifest = json.loads((PAIRED_REFERENCE/'input_manifest.json').read_text(encoding='utf-8'))
if (input_manifest['status'] != 'complete_verified' or
        input_manifest['cohort_sha256'] != VERIFIED_MANIFEST['complete_article_ids_sha256'] or
        paired_reference_config['cohort_sha256'] != input_manifest['cohort_sha256']):
    raise ValueError('Paired comparison provenance mismatch')
if RUN_STAGE4_FULL:
    print('Phân tích ghép cặp tham chiếu run Stage 4 v21; lượt huấn luyện mới phải đánh giá riêng.')
else:
    if Path('/kaggle/input').exists():
        candidates = [Path('/kaggle/input/datasets/alexnguyen147/hm-datn-stage5-v35-predictions'),
                      Path('/kaggle/input/hm-datn-stage5-v35-predictions')]
        matches = [p/'stage5-v35-predictions.bin' for p in candidates
                   if (p/'stage5-v35-predictions.bin').is_file()]
        if len(matches) != 1:
            raise FileNotFoundError(f'Cần đúng một dataset prediction Stage 5 v35: {matches}')
        prediction_archive = matches[0]
        if hashlib.sha256(prediction_archive.read_bytes()).hexdigest() != input_manifest['archive_sha256']:
            raise ValueError('Stage 5 prediction archive SHA256 mismatch')
        extraction_root = WORK_ROOT/'results/paired_evidence_inputs'
        with zipfile.ZipFile(prediction_archive) as bundle:
            for member in bundle.namelist():
                target = (extraction_root/member).resolve()
                if not target.is_relative_to(extraction_root.resolve()):
                    raise ValueError(f'Unsafe Stage 5 archive member: {member}')
            bundle.extractall(extraction_root)
        STAGE5_PREDICTIONS = extraction_root/'reanalysis'
    else:
        STAGE5_PREDICTIONS = Path.cwd()/'results/stage5-v35/extracted/reanalysis'
        extraction_root = STAGE5_PREDICTIONS.parent
    for name, expected in input_manifest['files'].items():
        path = extraction_root/name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f'Stage 5 prediction file missing or changed: {path}')
    PAIRED_OUTPUT = WORK_ROOT/'results/paired_evidence_v1'
    evaluate_paired_evidence(RUN_DIR, STAGE5_PREDICTIONS, PAIRED_OUTPUT, repetitions=400)
    generated = pd.read_csv(PAIRED_OUTPUT/'paired_seed_results.csv')
    reference = pd.read_csv(PAIRED_REFERENCE/'paired_seed_results.csv')
    keys = ['family','scenario','seed','left_model','right_model']
    generated = generated.sort_values(keys).reset_index(drop=True)
    reference = reference.sort_values(keys).reset_index(drop=True)
    if not generated[keys].equals(reference[keys]):
        raise ValueError('Paired result keys differ from verified reference')
    numeric = ['left_MAE','right_MAE','MAE_difference','relative_difference_pct',
               'CI95_low','CI95_high']
    if not np.allclose(generated[numeric], reference[numeric], rtol=0, atol=1e-5):
        raise ValueError('Paired results differ from verified reference')
    summary = pd.read_csv(PAIRED_OUTPUT/'paired_summary.csv')
    print('Đã tái tính', len(generated), 'so sánh theo seed từ dự báo gốc; test đã dùng trước đó.')
    display(summary[['family','scenario','left_model','right_model','MAE_difference_mean',
                     'MAE_difference_sd','favorable_seeds','n_seeds']].round(4))
    highlighted = generated[((generated.family == 'stage4_modalities') &
                             (generated.left_model == 'fusion_full')) |
                            ((generated.scenario == 'missing_image_text') &
                             (generated.family.isin(['dropout_effect','dropout_probability',
                                                     'mask_strategy','sales_only_reference'])))]
    display(highlighted[['family','left_model','right_model','seed','MAE_difference',
                         'CI95_low','CI95_high']].round(4))
    panels = [('stage4_modalities','full','Ảnh/text so với sales-only'),
              ('dropout_probability','missing_image_text','p=0,3 so với p=0,2'),
              ('mask_strategy','missing_image_text','Mask học được so với zero')]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    for ax, (family, scenario, title) in zip(axes, panels):
        view = summary[(summary.family == family) & (summary.scenario == scenario)]
        ax.barh(view.left_model, view.MAE_difference_mean,
                xerr=view.MAE_difference_sd.fillna(0), color='#3b82f6', capsize=3)
        ax.axvline(0, color='#555', linewidth=1)
        ax.set(title=title, xlabel='MAE trái − MAE phải')
        ax.grid(axis='x', alpha=.2)
    fig.suptitle('Dự báo ghép cặp trên test lịch sử • mean ± SD theo ba seed')
    fig.tight_layout()
    plt.show()
"""

CONFIRMATION_MARKDOWN = """## Điều kiện để kiểm chứng trên thời gian mới

Các kết quả ở trên dùng lại giai đoạn test 2020-W27 đến 2020-W38. Không thể biến chính các tuần này thành holdout mới bằng cách đổi seed hoặc chạy thêm epoch. Muốn kiểm chứng mạnh hơn, cần **đóng băng kiến trúc, xác suất dropout, metric chính và cách chọn checkpoint trước khi thấy kết quả mới**, sau đó đánh giá trên dữ liệu thời gian về sau hoặc một bộ dữ liệu độc lập. Nếu chỉ có 104 tuần H&M hiện tại, có thể làm rolling-origin backtest lịch sử như phân tích độ ổn định, nhưng phải chọn lại sản phẩm chỉ từ giai đoạn train của từng fold; cohort 8.000 sản phẩm hiện tại được chọn theo mốc train cũ và sẽ làm sai lệch đánh giá các fold sớm hơn. Báo cáo phải gọi backtest đó là phân tích hồi cứu, không gọi là test độc lập cuối cùng.

Protocol đề xuất khi có dữ liệu mới: so `sales-only`, `sales+image`, `sales+text`, `full` trên cùng cohort; so dropout zero p=0,2 và p=0,3 với mask học được trên cùng các kịch bản thiếu; dùng ít nhất ba seed và tăng lên 5–10 nếu ngân sách cho phép; báo chênh lệch MAE ghép cặp, SD theo seed và khoảng tin cậy theo sản phẩm/mốc thời gian. Không chọn mô hình tiếp bằng test lịch sử đã xem."""

TEMPORAL_MARKDOWN = """## Backtest hồi cứu theo mốc thời gian

Ba fold dưới đây được tạo lại từ **giao dịch của phần train trong từng fold**, với 8.000 sản phẩm được chọn phân tầng riêng cho mỗi fold. Không dùng lại danh sách 8.000 sản phẩm hoặc embedding cũ của thí nghiệm chính để đánh giá các fold sớm. Cả ba fold vẫn thuộc bộ H&M lịch sử đã được nghiên cứu; chúng kiểm tra độ ổn định theo thời gian, **không phải tập test độc lập mới**.

Mặc định chỉ hiển thị preflight trên CPU. Khi bật `RUN_TEMPORAL_PILOT`, notebook yêu cầu GPU, trích xuất embedding ảnh/text của fold đầu và chỉ huấn luyện `fusion_sales`, `fusion_full` trên **validation**, một seed, tối đa ba epoch; pilot không đọc test. Sau khi xem pilot, lượt nhiều fold dùng một bộ embedding union được ghim cùng revision và chạy từng task Kaggle riêng để tránh quá thời gian. `RUN_TEMPORAL_FULL` mặc định tắt và cần chỉ rõ bundle embedding union đã được kiểm định."""

TEMPORAL_CODE = """import zipfile
from src.pipeline.run_temporal_backtest import run_temporal_pilot, run_temporal_fold

RUN_TEMPORAL_PILOT = False
RUN_TEMPORAL_FULL = False
TEMPORAL_FOLD = 'fold_2019w52'
TEMPORAL_TASK = 'modalities'
UNION_EMBEDDINGS_DIR_OVERRIDE = None
if RUN_TEMPORAL_PILOT and RUN_TEMPORAL_FULL:
    raise ValueError('Chọn một lượt pilot hoặc một task full mỗi Save Version')

expected_fold_manifest = json.loads((VERIFIED_ROOT/'temporal_backtest_input_manifest.json').read_text(encoding='utf-8'))
if Path('/kaggle/input').exists():
    candidates = [Path('/kaggle/input/datasets/alexnguyen147/hm-datn-temporal-folds-v1'),
                  Path('/kaggle/input/hm-datn-temporal-folds-v1')]
    matches = [root for root in candidates if (root/'temporal-folds-v1.bin').is_file()]
    if len(matches) != 1:
        raise FileNotFoundError(f'Cần đúng một dataset fold hồi cứu: {matches}')
    TEMPORAL_DATASET = matches[0]
else:
    TEMPORAL_DATASET = Path.cwd()/'artifacts/kaggle/temporal-folds-upload'
input_manifest = json.loads((TEMPORAL_DATASET/'input_manifest.json').read_text(encoding='utf-8'))
if input_manifest != expected_fold_manifest:
    raise ValueError('Fold dataset manifest khác source đã đóng băng')
fold_summary_path = TEMPORAL_DATASET/'backtest_manifest.json'
if hashlib.sha256(fold_summary_path.read_bytes()).hexdigest() != input_manifest['fold_manifest_sha256']:
    raise ValueError('Fold summary SHA256 mismatch')
fold_summary = json.loads(fold_summary_path.read_text(encoding='utf-8'))
fold_rows = [{'fold': name, 'train_end': info['train_end'], 'val_end': info['val_end'],
              'test_end': info['test_end'], 'selected': info['selected_count'],
              'existing_embedding_overlap': info['old_embedding_selection_overlap']}
             for name, info in fold_summary['folds'].items()]
print('Union:', fold_summary['union_article_count'], 'sản phẩm;',
      fold_summary['union_new_articles_vs_old_selection'], 'sản phẩm ngoài bộ embedding cũ.')
display(pd.DataFrame(fold_rows))

if RUN_TEMPORAL_PILOT or RUN_TEMPORAL_FULL:
    if not torch.cuda.is_available():
        raise RuntimeError('Bật GPU trước khi trích xuất/huấn luyện fold')
    source_archive = TEMPORAL_DATASET/'temporal-folds-v1.bin'
    if hashlib.sha256(source_archive.read_bytes()).hexdigest() != input_manifest['archive_sha256']:
        raise ValueError('Fold archive SHA256 mismatch')
    TEMPORAL_INPUTS = WORK_ROOT/'results/temporal_backtest/inputs'
    with zipfile.ZipFile(source_archive) as bundle:
        for member in bundle.namelist():
            if not (TEMPORAL_INPUTS/member).resolve().is_relative_to(TEMPORAL_INPUTS.resolve()):
                raise ValueError(f'Unsafe fold archive member: {member}')
        bundle.extractall(TEMPORAL_INPUTS)
    for name, expected in input_manifest['files'].items():
        path = TEMPORAL_INPUTS/name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f'Fold file missing or changed: {name}')
    if RUN_TEMPORAL_PILOT:
        TEMPORAL_RESULT = run_temporal_pilot(
            TEMPORAL_INPUTS, RAW_DIR/'images', WORK_ROOT/'results/temporal_backtest/pilot',
            fold_name=TEMPORAL_FOLD)
        print('Pilot validation hoàn tất:', TEMPORAL_RESULT)
        display(pd.read_csv(TEMPORAL_RESULT/'validation_results.csv').round(4))
    else:
        if UNION_EMBEDDINGS_DIR_OVERRIDE is None:
            raise ValueError('Chỉ rõ embedding fold được tạo từ cùng union encoder đã ghim revision')
        TEMPORAL_RESULT = run_temporal_fold(
            TEMPORAL_INPUTS, Path(UNION_EMBEDDINGS_DIR_OVERRIDE),
            WORK_ROOT/'results/temporal_backtest/full',
            fold_name=TEMPORAL_FOLD, task_name=TEMPORAL_TASK)
        print('Run hồi cứu hoàn tất:', TEMPORAL_RESULT)
        display(pd.read_csv(TEMPORAL_RESULT/'seed_summary.csv').round(4))
"""


def apply():
    notebook = nbformat.read(NOTEBOOK, as_version=4)
    notebook.cells = [cell for cell in notebook.cells if cell.get('id') not in
                      {'matched-stage3-intro', 'matched-stage3-table',
                       'verified-summary-intro', 'verified-summary-table',
                       'paired-evidence-intro', 'paired-evidence-table',
                       'confirmatory-protocol-notes',
                       'temporal-backtest-intro', 'temporal-backtest-preflight',
                       'stage6-readiness-notes'}]
    stage = 0
    stage5_done = any(c.cell_type == 'markdown' and c.source.startswith('## 5.5.1.')
                      for c in notebook.cells)
    stage5_numbers = {'1.': '5.1.', '2.': '5.2.', '3.': '5.3.', '4.': '5.4.',
                      '5.': '5.5.', '5.1.': '5.5.1.', '5.2.': '5.5.2.',
                      '5.3.': '5.5.3.', '5.4.': '5.5.4.', '6.': '5.6.',
                      '6.1.': '5.6.1.', '6.2.': '5.6.2.',
                      '6.3.': '5.6.3.', '6.4.': '5.6.4.'}
    for cell in notebook.cells:
        if cell.cell_type == 'code' and "Path('/kaggle/input').rglob('train_stage5.py')" in cell.source:
            cell.source = cell.source.replace(
                'root = Path.cwd()\n', "root = globals().get('CODE_ROOT', Path.cwd())\n")
            cell.source = cell.source.replace(
                "matches = [p for p in Path('/kaggle/input').rglob('train_stage5.py') if p.parent.name == 'pipeline']",
                "candidates = [Path('/kaggle/input/datasets/alexnguyen147/hm-datn-source-combined-v1'),\n"
                "                  Path('/kaggle/input/hm-datn-source-combined-v1')]\n"
                "    matches = [p/'src/pipeline/train_stage5.py' for p in candidates\n"
                "               if (p/'src/pipeline/train_stage5.py').is_file()]")
        if cell.cell_type == 'code' and "Path('/kaggle/input').rglob('full/full_training')" in cell.source:
            cell.source = cell.source.replace(
                "roots = sorted({p.parent.parent for p in Path('/kaggle/input').rglob('full/full_training')\n"
                "                    if (p.parent.parent/'pilot/dropout_zero').is_dir()})",
                "candidates = [Path('/kaggle/input/datasets/alexnguyen147/hm-stage5-v33-checkpoints'),\n"
                "                  Path('/kaggle/input/hm-stage5-v33-checkpoints')]\n"
                "    roots = [p for p in candidates if (p/'full/full_training').is_dir()\n"
                "             and (p/'pilot/dropout_zero').is_dir()]")
        if cell.cell_type != 'markdown':
            continue
        lines = cell.source.splitlines()
        if not lines:
            continue
        first = lines[0]
        if first.startswith('# Giai đoạn '):
            stage = int(first.split('Giai đoạn ', 1)[1].split(' ', 1)[0])
        elif first.startswith('## ') and 1 <= stage <= 5:
            body = first[3:]
            prefix = body.split(' ', 1)[0]
            if stage < 5 and prefix.rstrip('.').isdigit() and prefix.count('.') == 1:
                body = f'{stage}.{body}'
            elif stage == 5 and not stage5_done and prefix in stage5_numbers:
                body = stage5_numbers[prefix] + body[len(prefix):]
            lines[0] = '## ' + body
            cell.source = '\n'.join(lines)
    notebook.cells[0].source = notebook.cells[0].source.replace(
        'Notebook tổng hợp bốn giai đoạn', 'Notebook tổng hợp năm giai đoạn')
    index = next(i for i, cell in enumerate(notebook.cells)
                 if cell.cell_type == 'markdown' and cell.source.startswith('### Kết quả baseline'))
    notebook.cells[index+1:index+1] = [
        nbformat.v4.new_markdown_cell(STAGE3_MARKDOWN, id='matched-stage3-intro'),
        nbformat.v4.new_code_cell(STAGE3_CODE, id='matched-stage3-table'),
    ]
    notebook.cells.extend([
        nbformat.v4.new_markdown_cell(SUMMARY_MARKDOWN, id='verified-summary-intro'),
        nbformat.v4.new_code_cell(SUMMARY_CODE, id='verified-summary-table'),
        nbformat.v4.new_markdown_cell(PAIRED_MARKDOWN, id='paired-evidence-intro'),
        nbformat.v4.new_code_cell(PAIRED_CODE, id='paired-evidence-table'),
        nbformat.v4.new_markdown_cell(CONFIRMATION_MARKDOWN, id='confirmatory-protocol-notes'),
        nbformat.v4.new_markdown_cell(TEMPORAL_MARKDOWN, id='temporal-backtest-intro'),
        nbformat.v4.new_code_cell(TEMPORAL_CODE, id='temporal-backtest-preflight'),
        nbformat.v4.new_markdown_cell(READINESS_MARKDOWN, id='stage6-readiness-notes'),
    ])
    nbformat.validate(notebook)
    nbformat.write(notebook, NOTEBOOK)
    return len(notebook.cells)


if __name__ == '__main__':
    print(f'Cells: {apply()}')
