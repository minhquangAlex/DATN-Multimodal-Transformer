"""Rebuild the Kaggle notebook while preserving its Stage 5 section."""

from copy import deepcopy
import argparse
import csv
import json
from pathlib import Path
import uuid
import zipfile


ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / 'integrations/kaggle/archive/stages1-3-before-stage4.ipynb'
STAGE4 = ROOT / 'notebooks/04_multimodal_transformer.ipynb'
OUTPUT = ROOT / 'integrations/kaggle/datn-notebook/datn-notebook.ipynb'
SOURCE_ZIP = ROOT / 'artifacts/kaggle/source-combined-v1.zip'


def cell(kind, source):
    result = {'cell_type': kind, 'id': uuid.uuid4().hex[:8],
              'metadata': {}, 'source': source.splitlines(keepends=True)}
    if kind == 'code':
        result.update(execution_count=None, outputs=[])
    return result


def build(stage4_mode='pilot', full_seeds=(42, 43, 44)):
    if stage4_mode not in {'pilot', 'full'}:
        raise ValueError('stage4_mode must be pilot or full')
    if not full_seeds or len(set(full_seeds)) != len(full_seeds):
        raise ValueError('full_seeds must contain distinct seed values')
    old = json.loads(LEGACY.read_text(encoding='utf-8'))
    stage4 = json.loads(STAGE4.read_text(encoding='utf-8'))
    baseline_root = ROOT / 'results/v2/stage3_full_baselines_ablation'
    baseline_config = json.loads((baseline_root/'run_config.json').read_text(encoding='utf-8'))
    if baseline_config.get('status') != 'complete':
        raise ValueError('The Stage 3 baseline snapshot must come from a completed run')
    with (baseline_root/'seed_summary.csv').open(encoding='utf-8', newline='') as stream:
        baseline_rows = [row for row in csv.DictReader(stream)
                         if row['protocol'] == 'baseline' and row['scenario'] == 'full']
    baseline_table = [
        '### Kết quả baseline đã kiểm định (ảnh chụp từ run cũ)',
        '',
        f"Run `{baseline_config['run_id']}` (`status=complete`), tập test, L=12, H=2. "
        'Số liệu lấy từ `results/v2/stage3_full_baselines_ablation/seed_summary.csv` '
        'trong project; phiên Kaggle hiện tại không huấn luyện lại các mô hình này.',
        '',
        '| Mô hình | MAE | RMSE | wMAPE (%) | Seed |',
        '|:--|--:|--:|--:|--:|',
    ]
    for row in sorted(baseline_rows, key=lambda item: float(item['MAE_mean'])):
        baseline_table.append('| {} | {:.3f} | {:.3f} | {:.2f} | {} |'.format(
            row['Model'], float(row['MAE_mean']), float(row['RMSE_mean']),
            float(row['wMAPE (%)_mean']), row['MAE_count']))
    baseline_table.append('')
    cells = [cell('markdown', '''# Transformer đa phương thức cho dự báo nhu cầu bán lẻ

Notebook tổng hợp năm giai đoạn của đồ án. Các cell tạo dữ liệu, trích xuất embedding và huấn luyện đều **tắt mặc định** vì đầu vào đã được lưu thành dataset và các thao tác này tốn thời gian. Bật cờ trong cell cấu hình khi cần chạy lại đúng giai đoạn.

## Mục lục

1. [Giai đoạn 1 — Khám phá và tiền xử lý dữ liệu](#Giai-đoạn-1-—-Khám-phá-và-tiền-xử-lý-dữ-liệu)
2. [Giai đoạn 2 — Trích xuất embedding ảnh và văn bản](#Giai-đoạn-2-—-Trích-xuất-embedding-ảnh-và-văn-bản)
3. [Giai đoạn 3 — Baseline và kiểm tra thiếu modality](#Giai-đoạn-3-—-Baseline-và-kiểm-tra-thiếu-modality)
4. [Giai đoạn 4 — Transformer đa phương thức](#Giai-đoạn-4-—-Transformer-đa-phương-thức)
5. [Giai đoạn 5 — Học với modality bị thiếu](#Giai-đoạn-5-—-Học-với-modality-bị-thiếu)

Các tiêu đề cũng xuất hiện trong **Table of contents** của Kaggle.
'''), cell('code', '''from pathlib import Path
import json, os, sys
import pandas as pd
import torch
from IPython.display import display

RUN_STAGE1_BUILD = False
RUN_STAGE2_EXTRACTION = False
RUN_STAGE3_TRAIN = False
RUN_STAGE4_SMOKE = False
RUN_STAGE4_PILOT = False
RUN_STAGE4_FULL = False

if RUN_STAGE4_FULL and (RUN_STAGE1_BUILD or RUN_STAGE2_EXTRACTION or RUN_STAGE3_TRAIN):
    raise ValueError('Chạy từng giai đoạn tốn tài nguyên trong phiên riêng.')

CODE_ROOT = Path.cwd()
if not (CODE_ROOT/'src/pipeline/train_stage4.py').is_file():
    roots = [Path('/kaggle/input/datasets/alexnguyen147/hm-datn-source-combined-v1'),
             Path('/kaggle/input/hm-datn-source-combined-v1')]
    matches = [p for p in roots if (p/'src/pipeline/train_stage4.py').is_file()]
    if len(matches) != 1:
        raise FileNotFoundError(f'Cần đúng một source thống nhất chứa src/: {matches}')
    CODE_ROOT = matches[0]
sys.path.insert(0, str(CODE_ROOT))
from src.utils.paths import resolve_data_dir, resolve_raw_dir, resolve_embeddings_dir
WORK_ROOT = Path('/kaggle/working') if Path('/kaggle/input').exists() else CODE_ROOT
DATA_DIR = resolve_data_dir(CODE_ROOT)
EMBEDDINGS_DIR = resolve_embeddings_dir(CODE_ROOT)
RAW_DIR = resolve_raw_dir(CODE_ROOT)
print('Source:', CODE_ROOT, '| Stage 1:', DATA_DIR, '| Embedding:', EMBEDDINGS_DIR)
print('Raw:', RAW_DIR, '| Output:', WORK_ROOT, '| Device:', 'cuda' if torch.cuda.is_available() else 'cpu')
''')]

    cells += [cell('markdown', '# Giai đoạn 1 — Khám phá và tiền xử lý dữ liệu\n'
                           'Nguồn dữ liệu H&M được đọc từ competition. Bộ Stage 1 v2 đã tạo được gắn trong Input.\n'),
              cell('markdown', '## 1. EDA và kiểm tra dữ liệu\n'),
              cell('code', '''from src.config import DataConfig
from src.data.eda import run_eda
CONFIG = DataConfig()
stage1_summary = json.loads((DATA_DIR/'stage1_summary.json').read_text(encoding='utf-8'))
print('Tóm tắt Stage 1 đã lưu:')
display(stage1_summary)
if RUN_STAGE1_BUILD:
    eda = run_eda(RAW_DIR, output_dir=WORK_ROOT/'eda/v2')
else:
    print('EDA đầy đủ đã bỏ qua; bật RUN_STAGE1_BUILD để chạy lại.')
'''), cell('markdown', '## 2. Tổng hợp tuần, chọn mẫu và zero filling\n'),
              cell('code', '''from src.pipeline.run_stage1_stage2 import run_stage1_stage2
PROCESSED_DIR = WORK_ROOT/'processed_data/v2'
if RUN_STAGE1_BUILD:
    summary = run_stage1_stage2(RAW_DIR, PROCESSED_DIR, CONFIG)
    display(summary)
else:
    print('Dùng bộ Stage 1 v2 hiện có:', DATA_DIR)
'''), cell('markdown', '## 3. Xuất bộ dữ liệu Stage 1\n'),
              cell('code', '''import shutil
if RUN_STAGE1_BUILD:
    stage1_archive = shutil.make_archive(str(WORK_ROOT/'hm-stage1-v2'), 'zip', root_dir=PROCESSED_DIR)
    print('Archive:', stage1_archive)
else:
    print('Dataset đầu vào đã có: alexnguyen147/hm-stage1-v2')
''')]

    cells += [cell('markdown', '# Giai đoạn 2 — Trích xuất embedding ảnh và văn bản\n'
                           'Dùng embedding v2 đã kiểm định; cell trích xuất lại được giữ để tái lập.\n'),
              cell('markdown', '## 1. Kiểm tra ảnh thật và độ phủ embedding\n'),
              cell('code', '''from PIL import Image
from src.features.extract_embeddings import image_path
SELECTED_PATH = DATA_DIR/'selected_articles.csv'
IMAGES_DIR = RAW_DIR/'images'
selected = pd.read_csv(SELECTED_PATH, dtype={'article_id': str})
for key in selected.article_id.sample(min(3, len(selected)), random_state=42):
    path = image_path(IMAGES_DIR, key)
    print(key, path)
    if path.is_file():
        with Image.open(path) as source:
            preview = source.convert('RGB')
            preview.thumbnail((224, 224))
            display(preview)
metadata = json.loads((EMBEDDINGS_DIR/'metadata.json').read_text(encoding='utf-8'))
print('Embedding metadata:', metadata)
'''), cell('markdown', '## 2. Trích xuất và kiểm định\n'),
              cell('code', '''from src.features.extract_embeddings import extract_embeddings
if RUN_STAGE2_EXTRACTION:
    if not torch.cuda.is_available():
        raise RuntimeError('Bật GPU để trích xuất lại embedding ảnh.')
    report = extract_embeddings(SELECTED_PATH, IMAGES_DIR, WORK_ROOT/'embeddings/v2', 64,
        max_missing_image_fraction=0.05, image_revision='main', text_revision='main')
    display(report)
else:
    print('Dùng embedding đã lưu: alexnguyen147/hm-embeddings-8k')
''')]

    cells += [cell('markdown', '# Giai đoạn 3 — Baseline và kiểm tra thiếu modality\n'
                           'Cấu hình gốc được giữ nguyên; huấn luyện chỉ chạy khi bật cờ.\n'),
              cell('markdown', '\n'.join(baseline_table)),
              cell('markdown', '## 1. Cấu hình và huấn luyện baseline\n'),
              cell('code', '''from src.pipeline.train_baselines import run_all_baselines
BASELINE_MODELS = ['zero', 'last_value', 'moving_average', 'linear', 'mlp',
                   'lstm', 'transformer', 'multimodal_mlp']
BASELINE_SEEDS = [42, 43, 44]
BASELINE_DIR = None
if RUN_STAGE3_TRAIN:
    if not torch.cuda.is_available():
        raise RuntimeError('Bật GPU trước khi huấn luyện các baseline.')
    BASELINE_DIR = run_all_baselines(epochs=30, patience=5, seeds=BASELINE_SEEDS,
        batch_size=256, processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
        output_dir=WORK_ROOT/'results/v2', models=BASELINE_MODELS, seq_len=12, pred_len=2,
        target_transform='log1p', retrained_ablation=True)
else:
    print('Đã bỏ qua huấn luyện baseline. Kết quả cũ có trong phiên bản Kaggle trước Giai đoạn 4.')
'''), cell('markdown', '## 2. Kết quả và độ suy giảm theo modality\n'),
              cell('code', '''if BASELINE_DIR is not None:
    for filename in ('baseline_results.csv', 'seed_summary.csv',
                     'robustness_comparison.csv', 'detailed_metrics.csv'):
        path = BASELINE_DIR/filename
        if path.is_file():
            print(filename)
            display(pd.read_csv(path).head(30))
else:
    print('Không tính metric mới khi chưa chạy lại baseline.')
'''), cell('markdown', '## 3. Lưu kết quả baseline\n'),
              cell('code', '''if BASELINE_DIR is not None:
    baseline_archive = shutil.make_archive(str(WORK_ROOT/('baseline-results-'+BASELINE_DIR.name)),
                                           'zip', root_dir=BASELINE_DIR)
    print('Archive:', baseline_archive)
''')]

    if OUTPUT.is_file():
        current = json.loads(OUTPUT.read_text(encoding='utf-8'))
        stage4_start = next(i for i, item in enumerate(current['cells'])
                            if item['cell_type'] == 'markdown' and
                            ''.join(item['source']).startswith('# Giai đoạn 4 —'))
        # Preserve every Stage 1-3 cell, including its id, content and outputs.
        cells = deepcopy(current['cells'][:stage4_start])
    setup = ''.join(cells[1]['source'])
    for name, value in (('RUN_STAGE4_SMOKE', False),
                        ('RUN_STAGE4_PILOT', stage4_mode == 'pilot'),
                        ('RUN_STAGE4_FULL', stage4_mode == 'full')):
        lines = [line for line in setup.splitlines(keepends=True)
                 if not line.startswith(name + ' = ')]
        setup = ''.join(lines)
        anchor = 'RUN_STAGE3_TRAIN = False\n'
        if anchor not in setup:
            raise ValueError('Combined notebook setup cell has changed unexpectedly')
        setup = setup.replace(anchor, anchor + f'{name} = {value}\n', 1)
    cells[1]['source'] = setup.splitlines(keepends=True)
    cells[1]['outputs'] = []
    cells[1]['execution_count'] = None
    preserved_prefix = len(cells)

    cells += [cell('markdown', '# Giai đoạn 4 — Transformer đa phương thức\n'
                           'Kết hợp chuỗi bán hàng, ảnh và văn bản trên cùng tập sản phẩm đủ ba nguồn.\n'),
              cell('markdown', '## 1. Kiểm định đầu vào và trực quan hóa\n'),
              cell('code', '''from src.data.dataset import HMDataModule
from src.pipeline.train_stage4 import MODEL_NAMES, run_stage4
dm = HMDataModule(dataset_index_path=DATA_DIR/'dataset_index.csv',
    image_emb_path=EMBEDDINGS_DIR/'image/image_embeddings.pt',
    text_emb_path=EMBEDDINGS_DIR/'text/text_embeddings.pt',
    metadata_path=EMBEDDINGS_DIR/'metadata.json', complete_modalities_only=True,
    seq_len=12, pred_len=2, use_embeddings=True, require_full=False)
dm.setup()
print('Sản phẩm đủ modality:', len(dm.article_ids))
display(pd.DataFrame(dm.split_summary).T)
print('Độ phủ:', dm.embedding_report)
'''), deepcopy(stage4['cells'][6]),
              cell('markdown', '## 2. Kiểm thử ngắn (smoke)\n'
                               'Chạy một mô hình, một seed, hai epoch trên vài batch; không dùng metric này trong báo cáo.\n'),
              cell('code', '''SMOKE_DIR = None
if RUN_STAGE4_SMOKE:
    SMOKE_DIR = run_stage4(processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
        output_dir=WORK_ROOT/'results/stage4', models=['fusion_full'], seeds=[42],
        epochs=2, patience=2, batch_size=256, smoke=True, require_gpu=False)
    smoke_config = json.loads((SMOKE_DIR/'run_config.json').read_text(encoding='utf-8'))
    assert smoke_config['status'] == 'smoke_complete'
    print('Smoke:', smoke_config['device'], smoke_config['elapsed_seconds'])
    display(pd.read_csv(SMOKE_DIR/'checkpoints/seed42/fusion_full_history.csv'))
else:
    print('Smoke run trước đã hoàn thành ở Kaggle phiên bản 11; bật RUN_STAGE4_SMOKE để kiểm thử lại.')
'''), cell('markdown', '## 3. Pilot trên toàn bộ train/validation\n'
                                'Bật cờ ngay trong cell dưới đây để chạy một seed cho bốn đối chứng cốt lõi, tối đa năm epoch. Pilot yêu cầu GPU và không đọc test.\n'),
              cell('code', '''PILOT_DIR = None
PILOT_MODELS = ['sales_transformer', 'multimodal_mlp', 'fusion_sales', 'fusion_full']
if RUN_STAGE4_PILOT:
    if not torch.cuda.is_available():
        raise RuntimeError('Pilot trên tập đầy đủ cần GPU.')
    PILOT_DIR = run_stage4(processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
        output_dir=WORK_ROOT/'results/stage4', models=PILOT_MODELS, seeds=[42],
        seq_len=12, pred_len=2, batch_size=256, epochs=5, patience=2,
        validation_only=True, require_gpu=True)
    pilot_config = json.loads((PILOT_DIR/'run_config.json').read_text(encoding='utf-8'))
    assert pilot_config['status'] == 'validation_complete'
    pilot_results = pd.read_csv(PILOT_DIR/'validation_results.csv')
    display(pilot_results.sort_values('best_val_MAE'))
    display(pd.read_csv(PILOT_DIR/'robustness_comparison.csv'))
    ax = pilot_results.sort_values('best_val_MAE').plot.barh(
        x='Model', y='best_val_MAE', legend=False, figsize=(8, 4), color='#2563eb')
    ax.set(xlabel='Validation MAE (lượng bán gốc)', title='Pilot trên cùng 7.974 sản phẩm')
    ax.grid(axis='x', alpha=.2)
    plt.tight_layout()
    plt.show()
else:
    print('Pilot đã tắt; không tính metric mới trên validation.')
'''), cell('markdown', '## 4. Huấn luyện và đánh giá chính\n'
                                'Chỉ chạy khi đã bật GPU và chủ động bật RUN_STAGE4_FULL.\n'),
              cell('code', '''STAGE4_DIR = None
RUN_DIR = None
if RUN_STAGE4_FULL:
    if not torch.cuda.is_available():
        raise RuntimeError('Huấn luyện chính Giai đoạn 4 cần GPU.')
    STAGE4_DIR = run_stage4(processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
        output_dir=WORK_ROOT/'results/stage4', models=list(MODEL_NAMES), seeds=[42, 43, 44],
        seq_len=12, pred_len=2, batch_size=256, epochs=30, patience=5,
        learning_rate=1e-3, require_gpu=True)
    RUN_DIR = STAGE4_DIR
    config = json.loads((RUN_DIR/'run_config.json').read_text(encoding='utf-8'))
    assert config['status'] == 'complete'
    display(pd.read_csv(STAGE4_DIR/'seed_summary.csv'))
    display(pd.read_csv(STAGE4_DIR/'validation_results.csv'))
    display(pd.read_csv(STAGE4_DIR/'robustness_comparison.csv'))
else:
    print('Chưa chạy thí nghiệm chính; không có metric test Giai đoạn 4 để báo cáo.')
'''), cell('markdown', '### Biểu đồ học và metric test\n'
                                'Các biểu đồ chỉ được tạo từ CSV của run chính hoàn tất; MAE theo horizon lấy trung bình qua seed.\n'),
              deepcopy(stage4['cells'][14]),
              cell('markdown', '## 5. Lưu kết quả Giai đoạn 4\n'),
              cell('code', '''stage4_output = STAGE4_DIR or PILOT_DIR or SMOKE_DIR
if stage4_output is not None:
    stage4_archive = shutil.make_archive(str(WORK_ROOT/('stage4-'+stage4_output.name)),
                                         'zip', root_dir=stage4_output.parent,
                                         base_dir=stage4_output.name)
    print('Archive:', stage4_archive)
''')]

    # A Stage 4 rebuild must not silently discard the already authored Stage 5.
    if OUTPUT.is_file():
        current = json.loads(OUTPUT.read_text(encoding='utf-8'))
        stage5_start = next((i for i, existing in enumerate(current['cells'])
                             if existing['cell_type'] == 'markdown' and
                             ''.join(existing['source']).startswith('# Giai đoạn 5 —')), None)
        if stage5_start is not None:
            cells.extend(deepcopy(current['cells'][stage5_start:]))

    for c in cells[preserved_prefix:]:
        if c['cell_type'] == 'code':
            c['outputs'] = []
            c['execution_count'] = None
            if "STAGE4_DIR = run_stage4(" in ''.join(c['source']):
                source = ''.join(c['source'])
                expected = 'seeds=[42, 43, 44]'
                if source.count(expected) != 1:
                    raise ValueError('Stage 4 full-run seed setting changed unexpectedly')
                c['source'] = source.replace(expected, f'seeds={list(full_seeds)}').splitlines(keepends=True)
    notebook_metadata = deepcopy(old['metadata'])
    notebook_metadata.setdefault('kaggle', {}).update(
        accelerator='nvidiaTeslaT4', isGpuEnabled=False)
    notebook = {'cells': cells, 'metadata': notebook_metadata,
                'nbformat': 4, 'nbformat_minor': 5}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    SOURCE_ZIP.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(SOURCE_ZIP, 'w', compression=zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted((ROOT/'src').rglob('*.py')):
            bundle.write(path, arcname=path.relative_to(ROOT).as_posix())
    print(f'{len(cells)} cells; source archive: {SOURCE_ZIP}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage4-mode', choices=('pilot', 'full'), default='pilot')
    parser.add_argument('--full-seeds', nargs='+', type=int, default=[42, 43, 44])
    args = parser.parse_args()
    build(args.stage4_mode, args.full_seeds)
