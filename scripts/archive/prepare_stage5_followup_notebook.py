"""Add the version-33 follow-up to both Stage 5 notebooks without touching Stages 1-4."""
import json
from copy import deepcopy
from pathlib import Path
import uuid


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = (
    ROOT/'notebooks/05_missing_modalities.ipynb',
    ROOT/'integrations/kaggle/datn-notebook/datn-notebook.ipynb',
)
MARKER = '## 5. Phân tích bổ sung từ kết quả version 33'


def new_cell(kind, source):
    result = {'cell_type': kind, 'id': uuid.uuid4().hex[:8],
              'metadata': {}, 'source': source.splitlines(keepends=True)}
    if kind == 'code':
        result.update(execution_count=None, outputs=[])
    return result


CELLS = [
    new_cell('markdown', '''## 5. Phân tích bổ sung từ kết quả version 33

Các checkpoint của version 33 là đầu vào cố định. Kịch bản tỷ lệ thiếu, phân tích nhóm và 26 sản phẩm thiếu ảnh thật chỉ chạy suy luận; không huấn luyện lại chín mô hình. Hai thí nghiệm huấn luyện mới chỉ gồm đối chứng chuỗi bán hàng và ablation trên validation. Chỉ dùng test để đánh giá các cấu hình đã định trước.
'''),
    new_cell('code', '''from pathlib import Path
import hashlib, json, shutil, zipfile
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display
from src.config import file_sha256, write_json
from src.pipeline.evaluate_stage5 import evaluate_stage5_v33
from src.pipeline.train_stage4 import run_stage4

WORK_ROOT = OUTPUT_DIR.parent.parent
RUN_STAGE5_REANALYSIS = False
RUN_STAGE5_SALES_BASELINES = False
RUN_STAGE5_VALIDATION_ABLATIONS = False
if any((RUN_STAGE5_REANALYSIS, RUN_STAGE5_SALES_BASELINES,
        RUN_STAGE5_VALIDATION_ABLATIONS)) and not torch.cuda.is_available():
    raise RuntimeError('Enable Kaggle GPU for the Stage 5 follow-up run')

VERSION33_ARCHIVE = None
if Path('/kaggle/input').exists():
    # Kaggle extracts uploaded ZIP datasets into read-only input directories.
    candidates = [Path('/kaggle/input/datasets/alexnguyen147/hm-stage5-v33-checkpoints'),
                  Path('/kaggle/input/hm-stage5-v33-checkpoints')]
    roots = [p for p in candidates if (p/'full/full_training').is_dir()
             and (p/'pilot/dropout_zero').is_dir()]
    if len(roots) != 1:
        raise FileNotFoundError(f'Attach exactly one private version-33 checkpoint dataset: {roots}')
    VERSION33_ROOT = roots[0]
else:
    VERSION33_ARCHIVE = Path('results/stage5-v33/download/stage5-results-full.zip').resolve()
    if not VERSION33_ARCHIVE.is_file():
        raise FileNotFoundError(VERSION33_ARCHIVE)
    VERSION33_ROOT = WORK_ROOT/'stage5-v33-reference'
    VERSION33_ROOT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(VERSION33_ARCHIVE) as bundle:
        for item in bundle.infolist():
            destination = (VERSION33_ROOT/item.filename).resolve()
            if not destination.is_relative_to(VERSION33_ROOT.resolve()):
                raise ValueError(f'Unsafe archive member: {item.filename}')
        bundle.extractall(VERSION33_ROOT)
VERSION33_FULL = VERSION33_ROOT/'full'
VERSION33_PILOT = VERSION33_ROOT/'pilot'
if not (VERSION33_FULL/'full_training').is_dir():
    raise FileNotFoundError('Version 33 full results missing from archive')
FOLLOWUP_DIR = OUTPUT_DIR/'followup_v33'
FOLLOWUP_DIR.mkdir(parents=True, exist_ok=True)
print('Version 33 reference:', VERSION33_ROOT,
      'archive sha256:', file_sha256(VERSION33_ARCHIVE) if VERSION33_ARCHIVE else None)
print('Follow-up output:', FOLLOWUP_DIR)
'''),
    new_cell('markdown', '''## 5.1. Tỷ lệ thiếu modality, sai số theo nhóm và 26 sản phẩm thiếu ảnh thật

Che cùng một tập sản phẩm ở mọi tuần dự báo; các tỷ lệ 0–100% dùng cùng thứ tự sản phẩm cho ba cấu hình. Metric ở 0% và 100% được đối chiếu với kết quả version 33, sai khác sẽ dừng notebook. Đây là suy luận từ checkpoint cũ.
'''),
    new_cell('code', '''REANALYSIS_DIR = None
if RUN_STAGE5_REANALYSIS:
    REANALYSIS_DIR = evaluate_stage5_v33(
        processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
        saved_full_dir=VERSION33_FULL, output_dir=FOLLOWUP_DIR/'reanalysis',
        mask_seed=2026, batch_size=512, require_gpu=True)
    report = json.loads((REANALYSIS_DIR/'run_config.json').read_text(encoding='utf-8'))
    assert report['status'] == 'complete'
    print('Reanalysis completed; natural image-missing products:',
          report['natural_missing_image_count'])
    display(pd.read_csv(REANALYSIS_DIR/'natural_missing_image.csv').groupby('experiment')
            [['MAE','RMSE','wMAPE (%)']].agg(['mean','std']))
'''),
    new_cell('code', '''if REANALYSIS_DIR is not None:
    rates = pd.read_csv(REANALYSIS_DIR/'missing_rate_summary.csv')
    fig, axes = plt.subplots(2, 2, figsize=(13, 9), sharex=True)
    for ax, scenario in zip(axes.flat,
                            ['missing_image','missing_text','missing_image_text','partial_history']):
        for name, frame in rates[rates.scenario.eq(scenario)].groupby('experiment'):
            frame = frame.sort_values('missing_fraction')
            ax.errorbar(frame.missing_fraction*100, frame.MAE_mean, yerr=frame.MAE_std,
                        marker='o', capsize=3, label=name)
        ax.set(title=scenario, xlabel='Sản phẩm bị thiếu (%)', ylabel='Test MAE')
        ax.grid(alpha=.25)
    axes[0,0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(REANALYSIS_DIR/'missing_rate_curve.png', dpi=160)
    display(fig)
    plt.close(fig)
    breakdown = pd.read_csv(REANALYSIS_DIR/'breakdown_metrics.csv')
    focus = breakdown[(breakdown.scenario.eq('missing_image_text')) &
                      (breakdown.group_type.isin(['horizon','sparsity_group']))]
    display(focus.groupby(['group_type','group_value','experiment'])[['MAE','RMSE']]
            .agg(['mean','std']))
    fig, ax = plt.subplots(figsize=(8,4))
    horizon = focus[focus.group_type.eq('horizon')].groupby(
        ['group_value','experiment']).MAE.mean().unstack()
    horizon.plot.bar(ax=ax, rot=0)
    ax.set(title='Thiếu cả ảnh và văn bản theo bước dự báo',
           xlabel='Tuần dự báo', ylabel='Test MAE')
    ax.grid(axis='y', alpha=.25)
    fig.tight_layout()
    fig.savefig(REANALYSIS_DIR/'missing_both_by_horizon.png', dpi=160)
    display(fig)
    plt.close(fig)
'''),
    new_cell('markdown', '''## 5.2. Đối chứng chỉ dùng chuỗi bán hàng trên cùng 7.974 sản phẩm

Hai mô hình chuỗi thời gian dùng cùng hash dữ liệu, cửa sổ 12→2, split, seed 42/43/44 và metric như version 33. Đây là run huấn luyện mới; không dùng baseline cũ trên 8.000 sản phẩm để so trực tiếp.
'''),
    new_cell('code', '''SALES_BASELINE_DIR = None
if RUN_STAGE5_SALES_BASELINES:
    SALES_BASELINE_DIR = run_stage4(
        processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
        output_dir=FOLLOWUP_DIR/'sales_baselines',
        models=('sales_transformer','fusion_sales'), seeds=(42,43,44),
        seq_len=12, pred_len=2, batch_size=256, epochs=30, patience=5,
        require_gpu=True)
    baseline_config = json.loads((SALES_BASELINE_DIR/'run_config.json').read_text(encoding='utf-8'))
    assert baseline_config['status'] == 'complete'
    reference_config = json.loads(next((VERSION33_FULL/'full_training').glob('*/run_config.json'))
                                  .read_text(encoding='utf-8'))
    for key in ('data_hashes','embedding_metadata_sha256','complete_article_ids_sha256',
                'split_summary','seq_len','pred_len','target_transform','forecast_protocol'):
        if baseline_config[key] != reference_config[key]:
            raise ValueError(f'Sales baseline cannot be compared: {key}')
    sales = pd.read_csv(SALES_BASELINE_DIR/'model_results.csv')
    full = pd.read_csv(next((VERSION33_FULL/'full_training').glob('*/model_results.csv')))
    comparison = pd.concat([sales, full], ignore_index=True)
    comparison.to_csv(FOLLOWUP_DIR/'sales_only_comparison.csv', index=False)
    display(comparison.groupby('Model')[['MAE','RMSE','wMAPE (%)']].agg(['mean','std','count']))
    fig, ax = plt.subplots(figsize=(9,4))
    stats = comparison.groupby('Model').MAE.agg(['mean','std'])
    ax.barh(stats.index, stats['mean'], xerr=stats['std'], capsize=3)
    ax.set(xlabel='Test MAE', title='Đối chứng trên cùng 7.974 sản phẩm')
    ax.grid(axis='x', alpha=.25)
    fig.tight_layout()
    fig.savefig(FOLLOWUP_DIR/'sales_only_comparison.png', dpi=160)
    display(fig)
    plt.close(fig)
'''),
    new_cell('markdown', '''## 5.3. Ablation xác suất và từng modality trên validation

Chạy seed 42, tối đa 8 epoch, chỉ đánh giá validation. Cấu hình p=0,2 cho cả ba modality được lấy từ pilot version 33; không cần train lại. Bảng này dùng để thiết kế thí nghiệm sau, không dùng test version 33 để chọn cấu hình.
'''),
    new_cell('code', '''ABLATION_RUNS = {}
ABLATION_CONFIGS = {
    'all_p01': {'image':.1,'text':.1,'history':.1},
    'all_p03': {'image':.3,'text':.3,'history':.3},
    'image_p02': {'image':.2},
    'text_p02': {'text':.2},
    'history_p02': {'history':.2},
}
if RUN_STAGE5_VALIDATION_ABLATIONS:
    for label, probabilities in ABLATION_CONFIGS.items():
        run = run_stage4(processed_data_dir=DATA_DIR, embeddings_dir=EMBEDDINGS_DIR,
            output_dir=FOLLOWUP_DIR/'validation_ablations'/label,
            models=('fusion_full',), seeds=(42,), seq_len=12, pred_len=2,
            batch_size=256, epochs=8, patience=3, validation_only=True,
            require_gpu=True, stage=5, missing_strategy='zero',
            train_dropout=probabilities)
        config = json.loads((run/'run_config.json').read_text(encoding='utf-8'))
        if config['status'] != 'validation_complete':
            raise RuntimeError(f'{label}: validation did not finish')
        ABLATION_RUNS[label] = str(run)
    original = next((VERSION33_PILOT/'dropout_zero').glob('*/run_config.json'))
    original_config = json.loads(original.read_text(encoding='utf-8'))
    if original_config['status'] != 'validation_complete':
        raise ValueError('Version 33 p=0.2 pilot is incomplete')
    reference_config = json.loads(next((VERSION33_FULL/'full_training').glob('*/run_config.json'))
                                  .read_text(encoding='utf-8'))
    for key in ('data_hashes','embedding_metadata_sha256','complete_article_ids_sha256',
                'split_summary','seq_len','pred_len','target_transform','forecast_protocol'):
        if original_config[key] != reference_config[key]:
            raise ValueError(f'Original p=0.2 pilot is incompatible: {key}')
        for label, folder in ABLATION_RUNS.items():
            new_config = json.loads((Path(folder)/'run_config.json').read_text(encoding='utf-8'))
            if new_config[key] != reference_config[key]:
                raise ValueError(f'{label} ablation is incompatible: {key}')
    rows = [{'config':'all_p02', 'best_val_MAE':pd.read_csv(original.parent/'validation_results.csv')
             .best_val_MAE.iloc[0], 'source_run_id':original_config['run_id']}]
    for label, folder in ABLATION_RUNS.items():
        folder = Path(folder)
        config = json.loads((folder/'run_config.json').read_text(encoding='utf-8'))
        rows.append({'config':label, 'best_val_MAE':pd.read_csv(folder/'validation_results.csv')
                     .best_val_MAE.iloc[0], 'source_run_id':config['run_id']})
    ablation = pd.DataFrame(rows).sort_values('best_val_MAE')
    ablation.to_csv(FOLLOWUP_DIR/'validation_ablation_summary.csv', index=False)
    display(ablation)
    fig, ax = plt.subplots(figsize=(8,4))
    ax.barh(ablation['config'], ablation['best_val_MAE'])
    ax.set(xlabel='Best validation MAE', title='Ablation seed 42, tối đa 8 epoch')
    ax.grid(axis='x', alpha=.25)
    fig.tight_layout()
    fig.savefig(FOLLOWUP_DIR/'validation_ablation.png', dpi=160)
    display(fig)
    plt.close(fig)
'''),
    new_cell('markdown', '''## 5.4. Kiểm tra đầu ra và đóng gói

Archive chứa manifest, các bảng, biểu đồ và dự báo theo kịch bản. Kết quả validation ablation chỉ là pilot; kết quả test của version 33 vẫn là mốc cố định.
'''),
    new_cell('code', '''completed = {
    'reanalysis': REANALYSIS_DIR is not None,
    'sales_baselines': SALES_BASELINE_DIR is not None,
    'validation_ablations': len(ABLATION_RUNS) == len(ABLATION_CONFIGS),
}
if any((RUN_STAGE5_REANALYSIS, RUN_STAGE5_SALES_BASELINES, RUN_STAGE5_VALIDATION_ABLATIONS)):
    requested = {
        'reanalysis': RUN_STAGE5_REANALYSIS,
        'sales_baselines': RUN_STAGE5_SALES_BASELINES,
        'validation_ablations': RUN_STAGE5_VALIDATION_ABLATIONS,
    }
    if any(requested[key] and not completed[key] for key in requested):
        raise RuntimeError(f'Incomplete Stage 5 follow-up: {completed}')
    write_json(FOLLOWUP_DIR/'followup_manifest.json', {
        'status':'complete', 'source_version':33,
        'source_archive_sha256':file_sha256(VERSION33_ARCHIVE) if VERSION33_ARCHIVE else None,
        'completed':completed, 'sales_baseline_run':str(SALES_BASELINE_DIR),
        'ablation_runs':ABLATION_RUNS,
    })
    archive = shutil.make_archive(str(WORK_ROOT/'stage5-followup-v33'),
                                  'zip', root_dir=FOLLOWUP_DIR)
    print('Stage 5 follow-up archive:', archive)
else:
    print('Follow-up flags are off; no new metric was calculated.')
'''),
]


def update(path):
    notebook = json.loads(path.read_text(encoding='utf-8'))
    cells = notebook['cells']
    final_start = next((i for i, item in enumerate(cells)
                        if ''.join(item['source']).startswith('## 6. Đánh giá cuối Giai đoạn 5')),
                       None)
    final_cells = deepcopy(cells[final_start:]) if final_start is not None else []
    start = next(i for i, cell in enumerate(cells)
                 if cell['cell_type'] == 'markdown' and
                 ''.join(cell['source']).startswith('# Giai đoạn 5 —'))
    # Remove an earlier generated follow-up, if this builder is run again.
    cells = cells[:next((i for i in range(start, len(cells))
                         if ''.join(cells[i]['source']).startswith(MARKER)), len(cells))]
    config = cells[start+2]
    source = ''.join(config['source'])
    for flag in ('RUN_SMOKE', 'RUN_PILOT', 'RUN_FULL'):
        source = source.replace(flag + ' = True', flag + ' = False')
    config['source'] = source.splitlines(keepends=True)
    config['execution_count'], config['outputs'] = None, []
    cells.extend(new_cell(cell['cell_type'], ''.join(cell['source'])) for cell in CELLS)
    cells.extend(final_cells)
    notebook['cells'] = cells
    path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1)+'\n', encoding='utf-8')


if __name__ == '__main__':
    for notebook_path in NOTEBOOKS:
        update(notebook_path)
        print(notebook_path)
