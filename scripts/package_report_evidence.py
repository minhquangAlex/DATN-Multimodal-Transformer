"""Gom đầu vào cho notebook báo cáo (v2) thành một dataset nhỏ.

Chỉ sao chép tệp đã có; không tính lại, không sửa nguồn.
Đầu ra trong artifacts/kaggle/report-evidence-v1/:
  report-evidence-v1.bin  CSV/JSON/PNG của các run đã hoàn tất
  gaps-inputs-v1.bin      mã src/, checkpoint p=0,3 và số đối chiếu cho phân tích bổ sung
  manifest.json, dataset-metadata.json
"""
import hashlib
import io
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts/kaggle/report-evidence-v1'
DOWNLOADS = ROOT / 'results/kaggle-downloads'
V34_ARCHIVE = ROOT / 'results/stage5-v34/download/stage5-followup-v33.zip'
V34_HASHES = {
    'validation_ablation_summary.csv': '9e02be0ed3b85c8030da00650432668b7415fcaee4e1719ea282e4bd4ab39437',
    'sales_only_comparison.csv': 'eb16cccbd3d0f42fdc2eff81e4c3d28c15e715bc7384cf35f6fa6252e3cf0373',
}
# thư mục trong bundle -> (Kaggle version, thư mục kết quả, tên file)
COLD_START = {
    'cohort_baselines': ('v56-run-b', 'cold_start_v1', ('baseline_results.csv', 'baseline_results_by_launch_volume.csv',
                                                      'cold_start_summary.json', 'run_config.json')),
    'embedding_baselines': ('v53-embeddings', 'cold_start_v1_embedding_baselines',
                            ('embedding_baseline_results.csv', 'embedding_paired_differences.csv', 'run_config.json')),
    'transformer_v54': ('v54-transformer', 'cold_start_v1_transformer',
                        ('transformer_results.csv', 'transformer_summary.csv', 'transformer_paired_differences.csv',
                         'transformer_paired_differences_posthoc.csv', 'gbm_reference.json', 'run_config.json')),
    'run_a': ('v55-run-a', 'cold_start_v1_gdrop_dev',
              ('transformer_results.csv', 'transformer_summary.csv', 'gdrop_paired.csv', 'selected_variant.json',
               'run_config.json')),
    'run_b_val': ('v56-run-b', 'cold_start_v1_final',
                  ('transformer_results.csv', 'transformer_summary.csv', 'final_paired.csv', 'run_config.json')),
    'run_b_test': ('v56-run-b', 'cold_start_v1_test',
                   ('transformer_results.csv', 'transformer_summary.csv', 'test_paired_differences.csv',
                    'test_evaluation_marker.json', 'run_config.json')),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def collect():
    files, sources = {}, {}

    def add(name, data, source):
        files[name] = data
        sources[name] = source

    verified = ROOT / 'reference/verified'
    manifest = json.loads((verified / 'manifest.json').read_text(encoding='utf-8'))
    for relative, expected in manifest['files'].items():
        if sha((ROOT / relative).read_bytes()) != expected:
            raise ValueError(f'reference/verified đã thay đổi: {relative}')
    for path in sorted(verified.rglob('*')):
        if path.is_file():
            add('verified/' + path.relative_to(verified).as_posix(), path.read_bytes(),
                path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(V34_ARCHIVE) as bundle:
        for name, expected in V34_HASHES.items():
            data = bundle.read(name)
            if sha(data) != expected:
                raise ValueError(f'Reference v34 không khớp hash: {name}')
            add('stage5_v34/' + name, data, f'{V34_ARCHIVE.relative_to(ROOT).as_posix()}::{name}')
    pilot = ROOT / 'results/temporal-backtest/v50_notebook_recovered'
    for name in ('validation_summary_from_notebook.csv', 'epoch_history_from_notebook.csv'):
        add('temporal_pilot/' + name, (pilot / name).read_bytes(), (pilot / name).relative_to(ROOT).as_posix())
    for folder, (version, results, names) in COLD_START.items():
        for name in names:
            path = DOWNLOADS / version / 'results' / results / name
            add(f'cold_start/{folder}/{name}', path.read_bytes(), path.relative_to(ROOT).as_posix())
    natural = ROOT / 'results/stage5-v35/extracted/reanalysis/natural_missing_image.csv'
    add('stage5_natural/natural_missing_image.csv', natural.read_bytes(), natural.relative_to(ROOT).as_posix())
    gaps = ROOT / 'results/missing_gaps_v1'
    for name in ('metrics_summary.csv', 'paired_by_seed.csv', 'attention_by_seed.csv', 'run_config.json'):
        add('missing_gaps_local/' + name, (gaps / name).read_bytes(), (gaps / name).relative_to(ROOT).as_posix())
    return files, sources


def collect_gap_inputs():
    files = {path.relative_to(ROOT).as_posix(): path.read_bytes() for path in sorted((ROOT / 'src').rglob('*.py'))}
    training = ROOT / 'results/stage5-v35/extracted/training'
    for path in sorted(training.rglob('*')):
        if path.name in ('run_config.json', 'best_fusion_full.pt'):
            files['p03/' + path.relative_to(training).as_posix()] = path.read_bytes()
    reference = ROOT / 'results/stage5-v35/extracted/reanalysis/missing_rate_seed_results.csv'
    files['reference/missing_rate_seed_results.csv'] = reference.read_bytes()
    return files


def zip_bytes(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as bundle:
        for name in sorted(files):
            # Mốc thời gian cố định để cùng đầu vào cho cùng một archive.
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            bundle.writestr(info, files[name])
    return buffer.getvalue()


def main():
    files, sources = collect()
    OUT.mkdir(parents=True, exist_ok=True)
    archive, gap_archive = zip_bytes(files), zip_bytes(collect_gap_inputs())
    (OUT / 'gaps-inputs-v1.bin').write_bytes(gap_archive)
    (OUT / 'report-evidence-v1.bin').write_bytes(archive)
    (OUT / 'manifest.json').write_text(json.dumps({
        'schema_version': 1, 'archive_sha256': sha(archive), 'gap_inputs_sha256': sha(gap_archive),
        'files': {name: sha(files[name]) for name in sorted(files)},
        'sources': dict(sorted(sources.items()))}, indent=1), encoding='utf-8')
    (OUT / 'dataset-metadata.json').write_text(json.dumps({
        'title': 'HM DATN Report Evidence V1', 'id': 'alexnguyen147/hm-datn-report-evidence-v1',
        'isPrivate': True, 'licenses': [{'name': 'CC0-1.0'}]}, indent=1), encoding='utf-8')
    print(f'{len(files)} tệp bằng chứng ({len(archive) / 1e6:.2f} MB); đầu vào phân tích bổ sung '
          f'{len(gap_archive) / 1e6:.2f} MB')


if __name__ == '__main__':
    main()
