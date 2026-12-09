"""Keep the standalone Stage 4 notebook's run modes and plots consistent."""

import json
from pathlib import Path
import uuid


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / 'notebooks/04_multimodal_transformer.ipynb'


def make_cell(kind, source):
    result = {'cell_type': kind, 'id': uuid.uuid4().hex[:8], 'metadata': {},
              'source': source.splitlines(keepends=True)}
    if kind == 'code':
        result.update(execution_count=None, outputs=[])
    return result


def main():
    notebook = json.loads(NOTEBOOK.read_text(encoding='utf-8'))
    cells = notebook['cells']
    previous_test_plots = next(''.join(item['source']) for item in cells
                               if item['cell_type'] == 'code' and
                               'horizon = detail[detail.group_type' in ''.join(item['source']))
    previous_test_plots = previous_test_plots.replace(
        "pivot = horizon.pivot(index='group_value', columns='Model', values='MAE').reindex(['1', '2'])",
        "pivot = horizon.pivot_table(index='group_value', columns='Model', "
        "values='MAE', aggfunc='mean').reindex(['1', '2'])",
    )
    assert 'pivot_table' in previous_test_plots

    cells[0]['source'] = '''# Giai đoạn 4 — Transformer đa phương thức

So sánh trên cùng 7.974 sản phẩm có ảnh và văn bản khả dụng. Notebook có ba chế độ rõ ràng: `smoke` kiểm tra vài batch, `pilot` học trên **toàn bộ train/validation** nhưng không đọc test, và `full` chạy ma trận sáu cấu hình × ba seed rồi mới đánh giá test. Kết quả Stage 3 trên 8.000 sản phẩm không phải đối chứng trực tiếp.
'''.splitlines(keepends=True)
    first = ''.join(cells[1]['source'])
    first = first.replace('import os, sys', 'import json, os, sys')
    first = first.replace("RUN_MODE = 'smoke'  # Chỉ đổi thành 'full' khi chủ động chạy thí nghiệm chính.",
                          "RUN_MODE = 'smoke'  # 'smoke', 'pilot', 'full' hoặc 'review'")
    first = first.replace("CODE_ROOT_OVERRIDE = None", "if RUN_MODE not in {'smoke', 'pilot', 'full', 'review'}:\n    raise ValueError('RUN_MODE không hợp lệ')\nCODE_ROOT_OVERRIDE = None")
    cells[1]['source'] = first.splitlines(keepends=True)
    preflight = ''.join(cells[4]['source']).replace(
        "REQUIRE_GPU = RUN_MODE == 'full' and Path('/kaggle/input').exists()",
        "REQUIRE_GPU = RUN_MODE in {'pilot', 'full'}")
    preflight = preflight.replace(
        "REQUIRE_GPU = RUN_MODE in {'pilot', 'full'} and Path('/kaggle/input').exists()",
        "REQUIRE_GPU = RUN_MODE in {'pilot', 'full'}")
    cells[4]['source'] = preflight.splitlines(keepends=True)
    cells[3]['source'] = '''## 1. Kiểm tra dữ liệu và thiết bị
Preflight xác nhận hash, thứ tự ID, độ phủ ảnh/văn bản và số cửa sổ sau lọc. `pilot` và `full` dừng trước khi train nếu Kaggle chưa cấp CUDA.
'''.splitlines(keepends=True)

    cells = cells[:7] + [
        make_cell('markdown', '''## 2. Smoke test — vài batch
Một seed, hai epoch; chỉ xác nhận forward/backward, checkpoint và thời gian. Không dùng metric smoke để kết luận chất lượng dự báo.
'''),
        make_cell('code', '''SMOKE_DIR = None
if RUN_MODE == 'smoke':
    SMOKE_DIR = run_stage4(processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
        output_dir=WORK_ROOT/'results/stage4', models=['fusion_full'], seeds=[42],
        epochs=2, patience=2, batch_size=256, smoke=True, require_gpu=False)
    smoke_config = json.loads((SMOKE_DIR/'run_config.json').read_text(encoding='utf-8'))
    assert smoke_config['status'] == 'smoke_complete'
    smoke_history = pd.read_csv(SMOKE_DIR/'checkpoints/seed42/fusion_full_history.csv')
    print('Smoke:', smoke_config['run_id'], smoke_config['device'], smoke_config['elapsed_seconds'])
    display(smoke_history)
else:
    print('Đã bỏ qua smoke test trong chế độ', RUN_MODE)
'''),
        make_cell('markdown', '''## 3. Pilot — toàn bộ train và validation
Chạy một seed cho bốn đối chứng quan trọng, tối đa năm epoch. Pilot lưu `validation_results.csv`, learning curves, thời gian từng epoch và bộ nhớ GPU; **không đọc tập test**. Chỉ so sánh các mô hình trong cùng run pilot.
'''),
        make_cell('code', '''PILOT_DIR = None
PILOT_MODELS = ['sales_transformer', 'multimodal_mlp', 'fusion_sales', 'fusion_full']
if RUN_MODE == 'pilot':
    PILOT_DIR = run_stage4(processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
        output_dir=WORK_ROOT/'results/stage4', models=PILOT_MODELS, seeds=[42],
        seq_len=12, pred_len=2, batch_size=256, epochs=5, patience=2,
        learning_rate=1e-3, validation_only=True, require_gpu=REQUIRE_GPU)
    pilot_config = json.loads((PILOT_DIR/'run_config.json').read_text(encoding='utf-8'))
    assert pilot_config['status'] == 'validation_complete'
    pilot_results = pd.read_csv(PILOT_DIR/'validation_results.csv')
    display(pilot_results.sort_values('best_val_MAE'))
    ax = pilot_results.sort_values('best_val_MAE').plot.barh(
        x='Model', y='best_val_MAE', legend=False, figsize=(8, 4), color='#2563eb')
    ax.set(xlabel='Validation MAE (lượng bán gốc)', title='Pilot trên cùng 7.974 sản phẩm')
    ax.grid(axis='x', alpha=.2)
    plt.tight_layout()
    plt.show()
else:
    print("Đã bỏ qua pilot; bật RUN_MODE = 'pilot' để đo toàn bộ train/validation.")
'''),
        make_cell('markdown', '''## 4. Thí nghiệm chính — sáu cấu hình, ba seed
Chỉ chạy sau khi pilot xác nhận thời gian và GPU. Cả sáu mô hình dùng cùng 7.974 sản phẩm, L=12, H=2, target `log1p`, chia thời gian và seed. Chọn checkpoint bằng validation MAE; test chỉ được đánh giá sau khi huấn luyện từng mô hình.
'''),
        make_cell('code', '''RUN_DIR = None
if RUN_MODE == 'full':
    RUN_DIR = run_stage4(processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
        output_dir=WORK_ROOT/'results/stage4', models=list(MODEL_NAMES), seeds=[42, 43, 44],
        seq_len=12, pred_len=2, batch_size=256, epochs=30, patience=5,
        learning_rate=1e-3, require_gpu=REQUIRE_GPU)
    config = json.loads((RUN_DIR/'run_config.json').read_text(encoding='utf-8'))
    assert config['status'] == 'complete'
    assert set(config['models']) == set(MODEL_NAMES) and config['seeds'] == [42, 43, 44]
    print('Run chính:', config['run_id'], 'sản phẩm:', config['complete_article_count'])
    display(pd.read_csv(RUN_DIR/'seed_summary.csv').sort_values('MAE_mean'))
    display(pd.read_csv(RUN_DIR/'validation_results.csv').sort_values(['Model', 'seed']))
else:
    print('Chưa có metric test Stage 4 trong chế độ', RUN_MODE)
'''),
        make_cell('markdown', '''### Biểu đồ kết quả chính
Learning curves và test metrics được đọc từ CSV của đúng `RUN_DIR`. Đồ thị theo horizon lấy trung bình qua seed, không trộn các lần chạy thành một dòng.
'''),
        make_cell('code', previous_test_plots),
        make_cell('markdown', '''## 5. Lưu kết quả
Archive chứa manifest, checkpoint, lịch sử, validation và test (nếu có). `smoke_complete` và `validation_complete` không được trình bày là run test hoàn tất.
'''),
        make_cell('code', '''import shutil
archive_dir = RUN_DIR or PILOT_DIR or SMOKE_DIR
if archive_dir is not None:
    archive_path = shutil.make_archive(str(WORK_ROOT/('stage4-'+archive_dir.name)),
                                       'zip', root_dir=archive_dir.parent,
                                       base_dir=archive_dir.name)
    print('Archive:', archive_path)
'''),
    ]
    for cell in cells:
        if cell['cell_type'] == 'code':
            cell['execution_count'] = None
            cell['outputs'] = []
    notebook['cells'] = cells
    NOTEBOOK.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + '\n',
                        encoding='utf-8')
    print(f'Updated {NOTEBOOK} ({len(cells)} cells)')


if __name__ == '__main__':
    main()
