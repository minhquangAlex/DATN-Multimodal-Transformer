"""Make the combined notebook display verified earlier results on a CPU replay run."""
from pathlib import Path

import nbformat


NOTEBOOK = Path(__file__).resolve().parents[1]/'integrations/kaggle/datn-notebook/datn-notebook.ipynb'


def replace(cell, old, new):
    if new in cell.source:
        return
    if old not in cell.source:
        raise ValueError(f'Cell {cell.get("id")} changed; expected text not found: {old[:80]}')
    cell.source = cell.source.replace(old, new, 1)


def append_once(cell, marker, addition):
    if marker in cell.source:
        return
    cell.source += '\n\n' + marker + '\n' + addition


def apply():
    notebook = nbformat.read(NOTEBOOK, as_version=4)
    cells = {cell.get('id'): cell for cell in notebook.cells if cell.cell_type == 'code'}
    replay_marker = 'REPLAY_STAGE5 = not any([RUN_SMOKE, RUN_PILOT, RUN_FULL])'
    stage5_start = cells['791223e9']
    if stage5_start.source.count(replay_marker) > 1:
        stage5_start.source = (stage5_start.source.split(replay_marker, 1)[0] + replay_marker +
                               stage5_start.source.rsplit(replay_marker, 1)[1])
    intro = ('\n\n**Chế độ xem lại kết quả:** Khi các cờ huấn luyện tắt, các mục Giai đoạn 3–5 '
             'đọc bảng, lịch sử học và hình đã lưu từ các version trước. Bảng sáu mô hình Giai đoạn 4 '
             'được đọc từ archive gốc version 21 do người dùng cung cấp, gồm CSV test, lịch sử học '
             'và checkpoint. Mọi hình tạo lại từ CSV đều ghi rõ nguồn.\n')
    first, rest = notebook.cells[0].source.split('## Mục lục', 1)
    if '**Chế độ xem lại kết quả:**' in first:
        first = first.split('**Chế độ xem lại kết quả:**', 1)[0].rstrip()
    notebook.cells[0].source = first.rstrip() + intro + '\n## Mục lục' + rest

    replace(cells['c756c329'],
            "    print('EDA đầy đủ đã bỏ qua; bật RUN_STAGE1_BUILD để chạy lại.')",
            "    print('Báo cáo Stage 1 v2 đã lưu; nguồn:', DATA_DIR/'stage1_summary.json')\n"
            "    display(pd.DataFrame([{'Chỉ số':'Sản phẩm ứng viên', 'Giá trị':stage1_summary['n_candidates']},\n"
            "                          {'Chỉ số':'Sản phẩm chọn', 'Giá trị':stage1_summary['n_selected_articles']},\n"
            "                          {'Chỉ số':'Tuần hoàn chỉnh', 'Giá trị':stage1_summary['n_weeks']},\n"
            "                          {'Chỉ số':'Tỷ lệ tuần không bán (%)',\n"
            "                           'Giá trị':round(stage1_summary['zero_fraction']*100, 2)}]))")
    replace(cells['ac14cb25'],
            "    print('Dùng bộ Stage 1 v2 hiện có:', DATA_DIR)",
            "    print('Bộ tuần Stage 1 v2 đã lưu:', DATA_DIR)\n"
            "    display(pd.DataFrame(stage1_summary['splits']).T)")

    replace(cells['9074befb'],
            "    print('Dùng embedding đã lưu: alexnguyen147/hm-embeddings-8k')",
            "    report_path = EMBEDDINGS_DIR/'validation_report.json'\n"
            "    if not report_path.is_file():\n"
            "        raise FileNotFoundError(f'Thiếu báo cáo kiểm định embedding: {report_path}')\n"
            "    report = json.loads(report_path.read_text(encoding='utf-8'))\n"
            "    if report.get('validation') != 'passed':\n"
            "        raise ValueError(f'Embedding chưa qua kiểm định: {report}')\n"
            "    print('Embedding v2 đã kiểm định; nguồn: alexnguyen147/hm-embeddings-8k')\n"
            "    display(report)")

    replace(cells['8c9e5f38'],
            "    print('Đã bỏ qua huấn luyện baseline. Kết quả cũ có trong phiên bản Kaggle trước Giai đoạn 4.')",
            "    STAGE3_ARCHIVE_DIR, archived_stage3_config = verified_run('stage3_8000')\n"
            "    print('Kết quả huấn luyện Stage 3 đã lưu:', archived_stage3_config['run_id'])\n"
            "    display(pd.read_csv(STAGE3_ARCHIVE_DIR/'seed_summary.csv').round(4))")
    replace(cells['4cece941'],
            "    print('Không tính metric mới khi chưa chạy lại baseline.')",
            "    for filename in ('baseline_results.csv', 'robustness_comparison.csv', 'detailed_metrics.csv'):\n"
            "        print('Stage 3 archived:', filename)\n"
            "        display(pd.read_csv(STAGE3_ARCHIVE_DIR/filename).head(30))")
    append_once(cells['1c1175cf'], '# Historical Stage 3 evidence archive',
                "if BASELINE_DIR is None:\n"
                "    baseline_archive = shutil.make_archive(str(WORK_ROOT/'stage3-archived-tables'),\n"
                "                                           'zip', root_dir=STAGE3_ARCHIVE_DIR)\n"
                "    print('Archive bảng kết quả cũ, không gồm checkpoint:', baseline_archive)")

    replace(cells['4f8fb282'],
            "    print('Smoke run trước đã hoàn thành ở Kaggle phiên bản 11; bật RUN_STAGE4_SMOKE để kiểm thử lại.')",
            "    display(pd.DataFrame([{'Nguồn':'Ghi chú notebook v21',\n"
            "        'Trạng thái':'Smoke v11 từng chạy',\n"
            "        'Giới hạn':'Không có metric/checkpoint smoke trong input hiện tại'}]))")
    replace(cells['ca7602c6'],
            "    print('Pilot đã tắt; không tính metric mới trên validation.')",
            "    pilot_folder = VERIFIED_ROOT/'stage4_pilot_v24'\n"
            "    pilot_config = json.loads((pilot_folder/'run_config.json').read_text(encoding='utf-8'))\n"
            "    if pilot_config['status'] != 'validation_complete':\n"
            "        raise ValueError('Stage 4 pilot cũ chưa hoàn tất')\n"
            "    pilot_results = pd.read_csv(pilot_folder/'validation_results.csv')\n"
            "    print('Pilot validation v24:', pilot_config['run_id'])\n"
            "    display(pilot_results.sort_values('best_val_MAE'))\n"
            "    display(pd.read_csv(pilot_folder/'robustness_comparison.csv'))")
    if "print('Chưa chạy thí nghiệm chính;" in cells['ec85a7b2'].source:
        replace(cells['ec85a7b2'],
            "    print('Chưa chạy thí nghiệm chính; không có metric test Giai đoạn 4 để báo cáo.')",
            "    STAGE4_SNAPSHOT_DIR = VERIFIED_ROOT/'stage4_v21_snapshot'\n"
            "    stage4_snapshot = json.loads((STAGE4_SNAPSHOT_DIR/'snapshot_manifest.json').read_text(encoding='utf-8'))\n"
            "    summary_v21 = pd.read_csv(STAGE4_SNAPSHOT_DIR/'displayed_seed_summary.csv')\n"
            "    validation_v21 = pd.read_csv(STAGE4_SNAPSHOT_DIR/'displayed_validation_results.csv')\n"
            "    if stage4_snapshot['status'] != 'rendered_notebook_snapshot' or len(summary_v21) != 6 or len(validation_v21) != 18:\n"
            "        raise ValueError('Ảnh chụp bảng Stage 4 v21 không đầy đủ')\n"
            "    print('Kết quả hiển thị trong notebook v21; run ID:', stage4_snapshot['observed_run_id'])\n"
            "    print('Giới hạn: thiếu CSV test theo seed, run_config và checkpoint gốc của run sáu mô hình.')\n"
            "    display(summary_v21.round(4))\n"
            "    display(validation_v21.round(4))")
    old_snapshot = cells['ec85a7b2'].source.split('else:\n', 1)[1]
    new_archive = (
        "    STAGE4_REPLAY = True\n"
        "    STAGE4_REFERENCE, reference_config = verified_run('stage4_main_v21')\n"
        "    archive_manifest = json.loads((STAGE4_REFERENCE/'archive_manifest.json').read_text(encoding='utf-8'))\n"
        "    if archive_manifest.get('status') != 'complete_verified':\n"
        "        raise ValueError('Archive gốc Stage 4 v21 chưa được xác thực')\n"
        "    if Path('/kaggle/input').exists():\n"
        "        roots = [Path('/kaggle/input/datasets/alexnguyen147/hm-datn-stage4-v21-full-output'),\n"
        "                 Path('/kaggle/input/hm-datn-stage4-v21-full-output')]\n"
        "        matches = [root/'stage4-v21-archive.bin' for root in roots\n"
        "                   if (root/'stage4-v21-archive.bin').is_file()]\n"
        "        if len(matches) != 1:\n"
        "            raise FileNotFoundError(f'Cần đúng một dataset archive Stage 4 v21: {matches}')\n"
        "        source_archive = matches[0]\n"
        "        if hashlib.sha256(source_archive.read_bytes()).hexdigest() != archive_manifest['archive_sha256']:\n"
        "            raise ValueError('SHA256 archive Stage 4 v21 không khớp')\n"
        "        import zipfile\n"
        "        extracted_root = WORK_ROOT/'results/stage4/v21_original'\n"
        "        with zipfile.ZipFile(source_archive) as bundle:\n"
        "            for member in bundle.namelist():\n"
        "                target = (extracted_root/member).resolve()\n"
        "                if not target.is_relative_to(extracted_root.resolve()):\n"
        "                    raise ValueError(f'Đường dẫn archive Stage 4 không an toàn: {member}')\n"
        "            bundle.extractall(extracted_root)\n"
        "        RUN_DIR = extracted_root/reference_config['run_id']\n"
        "    else:\n"
        "        RUN_DIR = Path.cwd()/'results/stage4-v21-original'/reference_config['run_id']\n"
        "    for name, expected_hash in archive_manifest['files'].items():\n"
        "        path = RUN_DIR/name\n"
        "        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:\n"
        "            raise ValueError(f'Archive Stage 4 thiếu hoặc sai hash: {path}')\n"
        "    config = json.loads((RUN_DIR/'run_config.json').read_text(encoding='utf-8'))\n"
        "    if config.get('status') != 'complete' or config.get('run_id') != archive_manifest['run_id']:\n"
        "        raise ValueError('Run Stage 4 v21 không khớp manifest')\n"
        "    summary_v21 = pd.read_csv(RUN_DIR/'seed_summary.csv')\n"
        "    validation_v21 = pd.read_csv(RUN_DIR/'validation_results.csv')\n"
        "    test_v21 = pd.read_csv(RUN_DIR/'model_results.csv')\n"
        "    if len(summary_v21) != 6 or len(validation_v21) != 18 or len(test_v21) != 18:\n"
        "        raise ValueError('Bảng Stage 4 v21 không đủ sáu mô hình × ba seed')\n"
        "    print('Archive Stage 4 gốc v21:', config['run_id'], '| SHA256 ZIP:', archive_manifest['archive_sha256'])\n"
        "    display(summary_v21.round(4))\n"
        "    display(validation_v21.round(4))\n"
        "    display(test_v21.round(4))"
    )
    cells['ec85a7b2'].source = cells['ec85a7b2'].source.split('else:\n', 1)[0] + 'else:\n' + new_archive
    cells['763cd2f4'].source = cells['763cd2f4'].source.replace(
        "FIGURE_DIR = RUN_DIR/'figures'", "FIGURE_DIR = (WORK_ROOT/'results/stage4/replay_figures' if globals().get('STAGE4_REPLAY', False)\n                  else RUN_DIR/'figures')")
    cells['763cd2f4'].source = cells['763cd2f4'].source.replace('FIGURE_DIR.mkdir(exist_ok=True)', 'FIGURE_DIR.mkdir(parents=True, exist_ok=True)')
    replace(cells['763cd2f4'],
            "    print('Không vẽ metric test từ smoke run.')",
            "    from IPython.display import Image as NotebookImage\n"
            "    for title, name in [('Đường học v21', 'learning_curves.png'),\n"
            "                        ('Metric test v21', 'test_metrics.png'),\n"
            "                        ('MAE theo horizon v21', 'horizon_mae.png')]:\n"
            "        print(title, '— hình đầu ra đã lưu trong notebook v21')\n"
            "        display(NotebookImage(filename=str(STAGE4_SNAPSHOT_DIR/name)))")
    archive_cell = cells['08a99e2f']
    base = archive_cell.source.split('# Historical Stage 4 evidence archive', 1)[0]
    base = base.split('# Full original Stage 4 version 21 archive', 1)[0].rstrip()
    archive_cell.source = base + (
        "\n\n# Full original Stage 4 version 21 archive\n"
        "if stage4_output is None:\n"
        "    print('Archive gốc v21 đã đính kèm dưới dạng dataset riêng tư:', RUN_DIR)\n"
        "    print('SHA256 ZIP nguồn:', archive_manifest['archive_sha256'])\n"
        "    print('18 checkpoint và 18 tệp dự báo theo seed đã được kiểm hash.')")

    replace(cells['282dfcfe'],
            "if any([RUN_SMOKE, RUN_PILOT, RUN_FULL]) and not torch.cuda.is_available():",
            "print('Stage 5: đọc lại kết quả v33 khi cả ba cờ huấn luyện tắt.')\n"
            "if any([RUN_SMOKE, RUN_PILOT, RUN_FULL]) and not torch.cuda.is_available():")
    replace(cells['791223e9'],
            "active_mode = 'full' if 'full' in run_groups else 'pilot' if 'pilot' in run_groups else None",
            "REPLAY_STAGE5 = not any([RUN_SMOKE, RUN_PILOT, RUN_FULL])\n"
            "if REPLAY_STAGE5:\n"
            "    if Path('/kaggle/input').exists():\n"
            "        candidates = [Path('/kaggle/input/datasets/alexnguyen147/hm-stage5-v33-checkpoints'),\n"
            "                      Path('/kaggle/input/hm-stage5-v33-checkpoints')]\n"
            "        roots = [p for p in candidates if (p/'full/full_training').is_dir()]\n"
            "        if len(roots) != 1:\n"
            "            raise FileNotFoundError(f'Cần dataset checkpoint v33: {roots}')\n"
            "        archived_root = roots[0]\n"
            "    else:\n"
            "        archived_root = Path.cwd()/'results/stage5-v33/extracted'\n"
            "    run_groups['full'] = {}\n"
            "    for name in ('full_training', 'dropout_zero', 'dropout_learned'):\n"
            "        matches = list((archived_root/'full'/name).glob('*/run_config.json'))\n"
            "        if len(matches) != 1 or json.loads(matches[0].read_text(encoding='utf-8')).get('status') != 'complete':\n"
            "            raise ValueError(f'Run Stage 5 v33 không đầy đủ: {name}')\n"
            "        run_groups['full'][name] = matches[0].parent\n"
            "    print('Đọc lại ba run đầy đủ từ version 33:', list(run_groups['full']))\n"
            "active_mode = 'full' if 'full' in run_groups else 'pilot' if 'pilot' in run_groups else None")
    replace(cells['791223e9'],
            "archived_root = CODE_ROOT/'results/stage5-v33/extracted'",
            "archived_root = Path.cwd()/'results/stage5-v33/extracted'")
    replace(cells['791223e9'],
            "print('Completed Stage 5 phases:', list(run_groups))",
            "print('Nguồn kết quả Stage 5:', list(run_groups),\n"
            "      '(đọc archive version 33)' if REPLAY_STAGE5 else '(run mới)')")
    replace(cells['7933cf1d'],
            "if run_groups:\n    archive = shutil.make_archive",
            "if run_groups and not REPLAY_STAGE5:\n    archive = shutil.make_archive")
    replace(cells['7933cf1d'],
            "else:\n    print('Chưa có run Stage 5 để đóng gói.')",
            "else:\n    print('Replay Stage 5: bảng và hình đọc từ checkpoint dataset v33; không tạo archive huấn luyện mới.')\n"
            "    display(pd.DataFrame([{'Cấu hình':name, 'Thư mục run':str(path)}\n"
            "                          for name, path in run_dirs.items()]))")

    append_once(cells['ca836278'], '# Historical Stage 5 reanalysis',
                "if not RUN_STAGE5_REANALYSIS:\n"
                "    REANALYSIS_DIR, reanalysis_config = verified_run('stage5_reanalysis_v35')\n"
                "    print('Phân tích thiếu modality từ v35; protocol:', reanalysis_config['protocol'])\n"
                "    natural = pd.read_csv(REANALYSIS_DIR/'natural_missing_image.csv')\n"
                "    display(natural.groupby('experiment')[['MAE','RMSE','wMAPE (%)']].agg(['mean','std']))")
    replace(cells['67785cae'],
            "    fig.savefig(REANALYSIS_DIR/'missing_rate_curve.png', dpi=160)",
            "    replay_figures = WORK_ROOT/'replay_figures'\n"
            "    replay_figures.mkdir(parents=True, exist_ok=True)\n"
            "    fig.savefig(replay_figures/'missing_rate_curve.png', dpi=160)")
    replace(cells['67785cae'],
            "    fig.savefig(REANALYSIS_DIR/'missing_both_by_horizon.png', dpi=160)",
            "    fig.savefig(replay_figures/'missing_both_by_horizon.png', dpi=160)")
    append_once(cells['69e7d98c'], '# Historical sales-only comparison',
                "if not RUN_STAGE5_SALES_BASELINES:\n"
                "    SALES_BASELINE_DIR, sales_config = verified_run('stage4_sales_7974')\n"
                "    historical_sales = pd.read_csv(CODE_ROOT/'reference/stage5-v34/sales_only_comparison.csv')\n"
                "    print('Đối chứng v34:', sales_config['run_id'])\n"
                "    display(historical_sales.groupby('Model')[['MAE','RMSE','wMAPE (%)']].agg(['mean','std','count']))")
    append_once(cells['fdfad13b'], '# Historical validation ablation',
                "if not RUN_STAGE5_VALIDATION_ABLATIONS:\n"
                "    ablation = pd.read_csv(CODE_ROOT/'reference/stage5-v34/validation_ablation_summary.csv')\n"
                "    print('Ablation validation v34, một seed; không phải metric test.')\n"
                "    display(ablation.sort_values('best_val_MAE'))")
    replace(cells['8ce81fdc'],
            "    print('Follow-up flags are off; no new metric was calculated.')",
            "    print('Kết quả follow-up đã lưu: reanalysis v35, sales-only v34, ablation validation v34.')\n"
            "    display(pd.DataFrame([{'Nguồn':'reanalysis v35', 'Trạng thái':reanalysis_config['status']},\n"
            "                          {'Nguồn':'sales-only v34', 'Trạng thái':sales_config['status']},\n"
            "                          {'Nguồn':'ablation validation v34', 'Trạng thái':'đã lưu bảng pilot'}]))")

    append_once(cells['09cbe021'], '# Historical p=0.3 training',
                "if not RUN_STAGE5_FINAL:\n"
                "    FINAL_TRAIN_RUN, final_config = verified_run('stage5_training_v35')\n"
                "    print('Huấn luyện p=0,3 đã hoàn tất ở version 35:', final_config['run_id'])\n"
                "    display(pd.read_csv(FINAL_TRAIN_RUN/'validation_results.csv'))\n"
                "    display(pd.read_csv(FINAL_TRAIN_RUN/'seed_summary.csv'))\n"
                "    histories = []\n"
                "    for path in sorted((FINAL_TRAIN_RUN/'checkpoints').glob('seed*/fusion_full_history.csv')):\n"
                "        frame = pd.read_csv(path); frame['seed'] = int(path.parent.name[4:]); histories.append(frame)\n"
                "    curve = pd.concat(histories).groupby('epoch').val_MAE.agg(['mean','std'])\n"
                "    ax = curve['mean'].plot(marker='o', figsize=(7, 4), title='p=0,3 • MAE validation theo epoch')\n"
                "    ax.set_ylabel('MAE'); ax.grid(alpha=.25); plt.tight_layout(); plt.show()")
    append_once(cells['b6861b46'], '# Historical p=0.3 missing-modality evaluation',
                "if not RUN_STAGE5_FINAL:\n"
                "    FINAL_REANALYSIS, analysis_config = verified_run('stage5_reanalysis_v35')\n"
                "    rates = pd.read_csv(FINAL_REANALYSIS/'missing_rate_summary.csv')\n"
                "    print('Đánh giá checkpoint cũ trên cùng tập test, nguồn v35.')\n"
                "    display(rates[rates.missing_fraction.eq(1)][['experiment','scenario',\n"
                "        'MAE_mean','MAE_std','RMSE_mean','wMAPE (%)_mean','MAE_degradation_pct_mean']].round(4))")
    append_once(cells['7a06718c'], '# Historical paired comparison and final curves',
                "if not RUN_STAGE5_FINAL:\n"
                "    FINAL_SUMMARY, paired_config = verified_run('stage5_paired_v35')\n"
                "    paired = pd.read_csv(FINAL_SUMMARY/'paired_article_bootstrap.csv')\n"
                "    display(paired[paired.scenario.eq('missing_image_text')]\n"
                "            [['experiment','seed','MAE_difference','CI95_low','CI95_high']].round(4))\n"
                "    display(pd.read_csv(FINAL_SUMMARY/'paired_seed_summary.csv').round(4))\n"
                "    fig, ax = plt.subplots(figsize=(9, 4))\n"
                "    view = rates[(rates.scenario.eq('missing_image_text')) &\n"
                "                 (rates.experiment.isin(['full_training','dropout_zero','dropout_zero_p03']))]\n"
                "    for name, frame in view.groupby('experiment'):\n"
                "        ax.plot(frame.missing_fraction*100, frame.MAE_mean, marker='o', label=name)\n"
                "    ax.set(xlabel='Sản phẩm bị thiếu (%)', ylabel='Test MAE',\n"
                "           title='Thiếu đồng thời ảnh và văn bản • version 35')\n"
                "    ax.legend(); ax.grid(alpha=.25); plt.tight_layout(); plt.show()")
    replace(cells['22793bda'],
            "    print('Final Stage 5 evaluation is disabled.')",
            "    print('Bằng chứng Stage 5 đã lưu và kiểm tra hash; không tạo checkpoint mới.')\n"
            "    display(pd.DataFrame([{'Run':'p=0,3 training', 'ID':final_config['run_id'],\n"
            "                           'Trạng thái':final_config['status']},\n"
            "                          {'Run':'reanalysis', 'ID':'version 35',\n"
            "                           'Trạng thái':analysis_config['status']},\n"
            "                          {'Run':'paired comparison', 'ID':'version 35',\n"
            "                           'Trạng thái':paired_config['status']}]))")

    nbformat.validate(notebook)
    nbformat.write(notebook, NOTEBOOK)
    return len(notebook.cells)


if __name__ == '__main__':
    print(f'Cells: {apply()}')
