"""Append the final Stage 5 experiment to the standalone and combined notebooks."""
import json
from pathlib import Path
import uuid


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = (ROOT/'notebooks/05_missing_modalities.ipynb',
             ROOT/'integrations/kaggle/datn-notebook/datn-notebook.ipynb')
MARKER = '## 6. Đánh giá cuối Giai đoạn 5'


def cell(kind, source):
    result = {'cell_type': kind, 'id': uuid.uuid4().hex[:8], 'metadata': {},
              'source': source.splitlines(keepends=True)}
    if kind == 'code':
        result.update(execution_count=None, outputs=[])
    return result


FINAL_CELLS = [
    cell('markdown', '''## 6. Đánh giá cuối Giai đoạn 5

Pilot validation version 34 cho p=0,3 MAE thấp nhất ở seed 42; chênh lệch với p=0,2 rất nhỏ. Vì vậy p=0,3 là **ứng viên cần kiểm chứng**, không phải kết luận thắng. Lượt này huấn luyện ba seed 42/43/44, chọn checkpoint bằng validation và đánh giá test trên cùng 7.974 sản phẩm. Các checkpoint version 33 là mốc cố định.
'''),
    cell('code', '''from src.pipeline.summarize_stage5_final import summarize_stage5_final

RUN_STAGE5_FINAL = False
FINAL_DIR = OUTPUT_DIR/'final_p03'
REFERENCE_DIR = (CODE_ROOT/'reference/stage5-v34' if
    (CODE_ROOT/'reference/stage5-v34/validation_ablation_summary.csv').is_file()
    else Path('results/stage5-v34/extracted').resolve())
EXPECTED_REFERENCES = {
    'validation_ablation_summary.csv':'9e02be0ed3b85c8030da00650432668b7415fcaee4e1719ea282e4bd4ab39437',
    'sales_only_comparison.csv':'eb16cccbd3d0f42fdc2eff81e4c3d28c15e715bc7384cf35f6fa6252e3cf0373',
}
for name, expected in EXPECTED_REFERENCES.items():
    path = REFERENCE_DIR/name
    if not path.is_file() or file_sha256(path) != expected:
        raise ValueError(f'Version 34 reference missing or changed: {path}')
pilot = pd.read_csv(REFERENCE_DIR/'validation_ablation_summary.csv')
assert pilot.iloc[0]['config'] == 'all_p03'
display(pilot)
if RUN_STAGE5_FINAL and not torch.cuda.is_available():
    raise RuntimeError('Bật GPU trước khi chạy đánh giá cuối Giai đoạn 5')
'''),
    cell('markdown', '''## 6.1. Huấn luyện ứng viên p=0,3

Cùng ngân sách 30 epoch, early stopping 5 epoch và ba seed như version 33. Test chỉ được đọc sau khi checkpoint được chọn bằng validation. Manifest phải báo `complete` trước khi so sánh.
'''),
    cell('code', '''FINAL_TRAIN_RUN = None
if RUN_STAGE5_FINAL:
    FINAL_TRAIN_RUN = run_stage4(
        processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
        output_dir=FINAL_DIR/'training', models=('fusion_full',),
        seeds=(42,43,44), seq_len=12, pred_len=2, batch_size=256,
        epochs=30, patience=5, require_gpu=True, stage=5,
        missing_strategy='zero',
        train_dropout={'image':.3,'text':.3,'history':.3})
    final_config = json.loads((FINAL_TRAIN_RUN/'run_config.json').read_text(encoding='utf-8'))
    if final_config['status'] != 'complete':
        raise RuntimeError('Final training did not complete')
    reference_config = json.loads(next((VERSION33_FULL/'full_training').glob('*/run_config.json'))
                                  .read_text(encoding='utf-8'))
    for key in ('data_hashes','embedding_metadata_sha256','complete_article_ids_sha256',
                'split_summary','seq_len','pred_len','target_transform','forecast_protocol'):
        if final_config[key] != reference_config[key]:
            raise ValueError(f'Final training not comparable with version 33: {key}')
    display(pd.read_csv(FINAL_TRAIN_RUN/'validation_results.csv'))
    display(pd.read_csv(FINAL_TRAIN_RUN/'seed_summary.csv'))
'''),
    cell('markdown', '''## 6.2. Đánh giá thiếu dữ liệu trên cùng mẫu test

Che ảnh, văn bản và cả hai ở các tỷ lệ 0–100%; lịch sử chỉ giữ 9, 6 hoặc 3 tuần gần nhất. Mỗi sản phẩm giữ cùng trạng thái thiếu ở mọi tuần dự báo. Nhóm 26 sản phẩm thiếu ảnh thật được báo riêng.
'''),
    cell('code', '''FINAL_REANALYSIS = None
if RUN_STAGE5_FINAL:
    FINAL_REANALYSIS = evaluate_stage5_v33(
        processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
        saved_full_dir=VERSION33_FULL, additional_run=FINAL_TRAIN_RUN,
        output_dir=FINAL_DIR/'reanalysis', mask_seed=2026,
        batch_size=512, require_gpu=True,
        scenarios=('missing_image','missing_text','missing_image_text',
                   'partial_history','partial_history_3','partial_history_9'))
    analysis_config = json.loads((FINAL_REANALYSIS/'run_config.json').read_text(encoding='utf-8'))
    if analysis_config['status'] != 'complete':
        raise RuntimeError('Final reanalysis did not complete')
    if analysis_config['complete_article_ids_sha256'] != final_config['complete_article_ids_sha256']:
        raise ValueError('Final analysis changed the product cohort')
    rates = pd.read_csv(FINAL_REANALYSIS/'missing_rate_summary.csv')
    display(rates[rates.missing_fraction.eq(1)][['experiment','scenario',
        'MAE_mean','MAE_std','RMSE_mean','wMAPE (%)_mean','MAE_degradation_pct_mean']])
'''),
    cell('markdown', '''## 6.3. Chênh lệch theo seed và sản phẩm

Hiệu MAE được tính trên cùng điểm dự báo với mô hình huấn luyện đầy đủ. Bootstrap lấy mẫu lại theo sản phẩm, giữ các thời điểm và horizon của sản phẩm cùng một cụm. Khoảng tin cậy này phản ánh khác biệt giữa sản phẩm; độ lệch chuẩn giữa ba seed được báo riêng. Đối chứng chỉ dùng doanh số v34 được hiển thị trên cùng cohort.
'''),
    cell('code', '''FINAL_SUMMARY = None
if RUN_STAGE5_FINAL:
    FINAL_SUMMARY = summarize_stage5_final(FINAL_REANALYSIS,
        FINAL_DIR/'paired_comparison', seeds=(42,43,44),
        repetitions=1000, bootstrap_seed=2026)
    paired = pd.read_csv(FINAL_SUMMARY/'paired_article_bootstrap.csv')
    display(paired[paired.scenario.eq('missing_image_text')]
            [['experiment','seed','MAE_difference','CI95_low','CI95_high']])
    display(pd.read_csv(FINAL_SUMMARY/'paired_seed_summary.csv'))
    sales = pd.read_csv(REFERENCE_DIR/'sales_only_comparison.csv')
    display(sales.groupby('Model')[['MAE','RMSE','wMAPE (%)']].agg(['mean','std','count']))
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    shown = rates[rates.scenario.isin(['missing_image','missing_text','missing_image_text'])]
    for (experiment, scenario), frame in shown.groupby(['experiment','scenario']):
        if experiment not in ('full_training','dropout_zero','dropout_zero_p03'):
            continue
        axes[0].plot(frame.missing_fraction*100, frame.MAE_mean,
                     marker='o', label=f'{experiment}: {scenario}')
    axes[0].set(xlabel='Sản phẩm bị thiếu (%)', ylabel='Test MAE',
                title='Ảnh và văn bản bị thiếu')
    axes[0].legend(fontsize=7)
    history = rates[(rates.missing_fraction.eq(1)) &
        (rates.scenario.isin(['partial_history_3','partial_history','partial_history_9']))]
    for experiment, frame in history.groupby('experiment'):
        frame = frame.assign(weeks=frame.scenario.map({
            'partial_history_3':3,'partial_history':6,'partial_history_9':9})).sort_values('weeks')
        axes[1].plot(frame.weeks, frame.MAE_mean, marker='o', label=experiment)
    axes[1].set(xlabel='Tuần lịch sử còn lại', ylabel='Test MAE',
                title='Thiếu một phần lịch sử')
    axes[1].legend(fontsize=7)
    for ax in axes:
        ax.grid(alpha=.25)
    fig.tight_layout()
    fig.savefig(FINAL_DIR/'stage5_final_curves.png', dpi=160)
    display(fig)
    plt.close(fig)
'''),
    cell('markdown', '''## 6.4. Đóng gói bằng chứng

Kết luận chỉ dùng các run có manifest `complete`. Pilot v34 và 26 sản phẩm thiếu ảnh thật được trình bày riêng với giới hạn cỡ mẫu.
'''),
    cell('code', '''if RUN_STAGE5_FINAL:
    manifests = [FINAL_TRAIN_RUN/'run_config.json',
                 FINAL_REANALYSIS/'run_config.json',
                 FINAL_SUMMARY/'run_config.json']
    if any(json.loads(path.read_text(encoding='utf-8'))['status'] != 'complete'
           for path in manifests):
        raise RuntimeError('Stage 5 final output is incomplete')
    write_json(FINAL_DIR/'final_manifest.json', {
        'status':'complete', 'selected_by':'version 34 validation pilot, seed 42',
        'candidate':'dropout_zero_p03', 'seeds':[42,43,44],
        'training_run':str(FINAL_TRAIN_RUN),
        'reanalysis':str(FINAL_REANALYSIS),
        'paired_comparison':str(FINAL_SUMMARY),
        'reference_hashes':EXPECTED_REFERENCES,
        'cohort_sha256':final_config['complete_article_ids_sha256'],
    })
    archive = shutil.make_archive(str(WORK_ROOT/'stage5-final-p03'),
                                  'zip', root_dir=FINAL_DIR)
    print('Stage 5 final archive:', archive)
else:
    print('Final Stage 5 evaluation is disabled.')
'''),
]


def update(path):
    notebook = json.loads(path.read_text(encoding='utf-8'))
    cells = notebook['cells']
    start = next((i for i, item in enumerate(cells)
                  if ''.join(item['source']).startswith(MARKER)), len(cells))
    cells = cells[:start]
    for item in cells:
        if item['cell_type'] != 'code':
            continue
        source = ''.join(item['source'])
        for flag in ('RUN_STAGE5_REANALYSIS', 'RUN_STAGE5_SALES_BASELINES',
                     'RUN_STAGE5_VALIDATION_ABLATIONS'):
            source = source.replace(flag + ' = True', flag + ' = False')
        if source != ''.join(item['source']):
            item['source'] = source.splitlines(keepends=True)
            item['execution_count'], item['outputs'] = None, []
    cells.extend(FINAL_CELLS)
    for index, item in enumerate(cells):
        if 'id' not in item:
            key = f'{path.name}:{index}:' + ''.join(item['source'])
            item['id'] = uuid.uuid5(uuid.NAMESPACE_URL, key).hex[:8]
    notebook['cells'] = cells
    path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1)+'\n', encoding='utf-8')


if __name__ == '__main__':
    for path in NOTEBOOKS:
        update(path)
        print(path)
