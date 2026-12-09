"""Package source and verified, small result tables for Kaggle."""
from pathlib import Path
import csv
import hashlib
import json
import zipfile


ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT/'artifacts/kaggle/stage5-source-upload-fixed/src.zip'
REFERENCES = {
    'validation_ablation_summary.csv': '9e02be0ed3b85c8030da00650432668b7415fcaee4e1719ea282e4bd4ab39437',
    'sales_only_comparison.csv': 'eb16cccbd3d0f42fdc2eff81e4c3d28c15e715bc7384cf35f6fa6252e3cf0373',
}
VERIFIED = {
    'stage3_8000': ROOT/'results/v2/stage3_full_baselines_ablation',
    'stage3_matched_7974': ROOT/'results/matched-baselines-7974',
    'stage4_main_v21': ROOT/'results/stage4-v21-original/20261023T021716Z_fe0e889f',
    'stage4_sales_7974': ROOT/'results/stage5-v34/extracted/sales_baselines/20261024T084402Z_b0a0dd4c',
    'stage5_training_v35': ROOT/'results/stage5-v35/extracted/training/20261024T171736Z_df04f7c9',
    'stage5_reanalysis_v35': ROOT/'results/stage5-v35/extracted/reanalysis',
    'stage5_paired_v35': ROOT/'results/stage5-v35/extracted/paired_comparison',
    'paired_evidence_v1': ROOT/'results/paired-evidence-v1',
}
STAGE4_PILOT = ROOT/'results/kaggle-downloads/stage4-v24-robustness/results/stage4/20261023T090541Z_f2031d1e'
STAGE4_SNAPSHOT = ROOT/'results/notebook-snapshots/stage4-v21'
STAGE4_RECOVERY = ROOT/'results/kaggle-downloads/stage4-robustness-3seed'
STAGE4_ARCHIVE_MANIFEST = ROOT/'results/stage4-v21-original/archive_manifest.json'
PAIRED_INPUT_MANIFEST = ROOT/'artifacts/kaggle/stage5-v35-predictions-upload/input_manifest.json'
PAIRED_INPUT_ARCHIVE = ROOT/'artifacts/kaggle/stage5-v35-predictions-upload/stage5-v35-predictions.bin'
TEMPORAL_INPUT_MANIFEST = ROOT/'artifacts/kaggle/temporal-folds-upload/input_manifest.json'
TEMPORAL_INPUT_ARCHIVE = ROOT/'artifacts/kaggle/temporal-folds-upload/temporal-folds-v1.bin'
TABLES = {
    'stage3_8000': ('seed_summary.csv', 'baseline_results.csv',
                    'robustness_comparison.csv', 'detailed_metrics.csv'),
    'stage3_matched_7974': ('matched_baselines.csv',),
    'stage4_main_v21': ('seed_summary.csv', 'model_results.csv', 'validation_results.csv',
                        'detailed_metrics.csv',
                        *(f'checkpoints/seed{seed}/{model}_history.csv'
                          for seed in (42, 43, 44)
                          for model in ('sales_transformer', 'multimodal_mlp', 'fusion_sales',
                                        'fusion_sales_image', 'fusion_sales_text', 'fusion_full')),
                        'figures/learning_curves.png', 'figures/test_metrics.png',
                        'figures/horizon_mae.png'),
    'stage4_sales_7974': ('seed_summary.csv',),
    'stage5_training_v35': ('seed_summary.csv', 'robustness_comparison.csv',
                            'validation_results.csv',
                            'checkpoints/seed42/fusion_full_history.csv',
                            'checkpoints/seed43/fusion_full_history.csv',
                            'checkpoints/seed44/fusion_full_history.csv'),
    'stage5_reanalysis_v35': ('missing_rate_summary.csv', 'breakdown_metrics.csv',
                              'natural_missing_image.csv'),
    'stage5_paired_v35': ('paired_seed_summary.csv', 'paired_article_bootstrap.csv'),
    'paired_evidence_v1': ('paired_seed_results.csv', 'paired_summary.csv'),
}


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def package():
    source_files = sorted((ROOT/'src').rglob('*.py'))
    if not source_files:
        raise FileNotFoundError('No source files found')
    inputs = [(path, path.relative_to(ROOT).as_posix()) for path in source_files]
    for name, digest in REFERENCES.items():
        path = ROOT/'results/stage5-v34/extracted'/name
        if not path.is_file() or file_sha256(path) != digest:
            raise ValueError(f'Version 34 reference changed: {path}')
        inputs.append((path, f'reference/stage5-v34/{name}'))
    provenance = {
        'schema_version': 2,
        'source': 'completed local result artifacts including original Stage 4 version 21 archive',
        'kaggle_notebook': 'alexnguyen147/datn-notebook',
        'versions': {'stage4_main_display': 21, 'stage4_recovery': [25, 26],
                     'stage4_sales': 34, 'stage5_full_training': 33,
                     'stage5_reanalysis': 35},
        'limitations': [
            'Stage 4 version 21 original six-model archive is available; its full checkpoints and predictions are attached as a separate private Kaggle dataset.',
            'Stage 4 robustness is reconstructed from seed 42 in a partial version 25 run and seeds 43-44 in a complete version 26 run.',
            'Stage 5 test data were inspected repeatedly; these results are not an independent final holdout.',
        ],
        'files': {},
        'source_files': {name: file_sha256(path) for path, name in inputs if name.startswith('src/')},
    }
    stage1_hashes = None
    for label, folder in VERIFIED.items():
        config_path = folder/'run_config.json'
        config = json.loads(config_path.read_text(encoding='utf-8'))
        if config.get('status') != 'complete':
            raise ValueError(f'Incomplete reference run: {config_path}')
        if stage1_hashes is None:
            stage1_hashes = config['data_hashes']
        elif config.get('data_hashes') and config['data_hashes'] != stage1_hashes:
            raise ValueError(f'Stage 1 data hashes differ: {config_path}')
        for path in [config_path, *(folder/name for name in TABLES[label])]:
            if not path.is_file():
                raise FileNotFoundError(path)
            name = f'reference/verified/{label}/{path.relative_to(folder).as_posix()}'
            provenance['files'][name] = file_sha256(path)
            inputs.append((path, name))
    provenance['stage1_hashes'] = stage1_hashes
    original = json.loads(STAGE4_ARCHIVE_MANIFEST.read_text(encoding='utf-8'))
    if (original.get('status') != 'complete_verified' or
            original.get('archive_sha256') != 'b84dea1a213ce04f88984ac3361aa338d7a7fbc29cb595011cf3b0827a2c1b0e' or
            original.get('run_id') != VERIFIED['stage4_main_v21'].name):
        raise ValueError('Original Stage 4 version 21 archive manifest mismatch')
    for relative, expected in original['files'].items():
        if file_sha256(VERIFIED['stage4_main_v21']/relative) != expected:
            raise ValueError(f'Original Stage 4 file changed: {relative}')
    archive_name = 'reference/verified/stage4_main_v21/archive_manifest.json'
    provenance['files'][archive_name] = file_sha256(STAGE4_ARCHIVE_MANIFEST)
    inputs.append((STAGE4_ARCHIVE_MANIFEST, archive_name))
    provenance['stage4_v21_archive_sha256'] = original['archive_sha256']
    paired_input = json.loads(PAIRED_INPUT_MANIFEST.read_text(encoding='utf-8'))
    if (paired_input.get('status') != 'complete_verified' or
            paired_input.get('archive_sha256') != file_sha256(PAIRED_INPUT_ARCHIVE) or
            paired_input.get('cohort_sha256') != original['cohort_sha256'] or
            paired_input.get('data_hashes') != stage1_hashes):
        raise ValueError('Paired comparison input archive mismatch')
    paired_name = 'reference/verified/paired_evidence_v1/input_manifest.json'
    provenance['files'][paired_name] = file_sha256(PAIRED_INPUT_MANIFEST)
    inputs.append((PAIRED_INPUT_MANIFEST, paired_name))
    temporal_input = json.loads(TEMPORAL_INPUT_MANIFEST.read_text(encoding='utf-8'))
    if (temporal_input.get('status') != 'complete_verified' or
            temporal_input.get('archive_sha256') != file_sha256(TEMPORAL_INPUT_ARCHIVE) or
            temporal_input.get('independent_final_holdout') is not False):
        raise ValueError('Retrospective fold input archive mismatch')
    temporal_name = 'reference/verified/temporal_backtest_input_manifest.json'
    provenance['files'][temporal_name] = file_sha256(TEMPORAL_INPUT_MANIFEST)
    inputs.append((TEMPORAL_INPUT_MANIFEST, temporal_name))
    matched_config = json.loads((VERIFIED['stage3_matched_7974']/'run_config.json').read_text(encoding='utf-8'))
    for path, expected in [
        (ROOT/'processed_data/v2/stage1_summary.json', stage1_hashes['stage1_summary.json']),
        (ROOT/'embeddings/v2/metadata.json', matched_config['embedding_metadata_sha256'])
    ]:
        if file_sha256(path) != expected:
            raise ValueError(f'Stage 1 or 2 metadata changed: {path}')
        archive_name = f'reference/verified/input_metadata/{path.name}'
        provenance['files'][archive_name] = expected
        inputs.append((path, archive_name))
    recovery_path = STAGE4_RECOVERY/'recovery_manifest.json'
    recovery = json.loads(recovery_path.read_text(encoding='utf-8'))
    if (recovery.get('status') != 'recovered_complete' or
            recovery.get('seeds') != [42, 43, 44] or
            recovery.get('provenance', {}).get('data_hashes') != stage1_hashes):
        raise ValueError('Stage 4 recovery is incomplete or uses different Stage 1 data')
    if recovery['provenance'].get('complete_article_ids_sha256') != matched_config['complete_article_ids_sha256']:
        raise ValueError('Stage 4 recovery cohort differs from matched baseline cohort')
    with (STAGE4_RECOVERY/'robustness_seed_results.csv').open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    expected_scenarios = {'full', 'missing_image', 'missing_text', 'missing_image_text', 'partial_history'}
    if len(rows) != 15 or {(int(row['seed']), row['scenario']) for row in rows} != {
            (seed, scenario) for seed in [42, 43, 44] for scenario in expected_scenarios}:
        raise ValueError('Stage 4 recovery is missing seed/scenario results')
    for name in ('recovery_manifest.json', 'robustness_summary.csv', 'robustness_seed_results.csv'):
        path = STAGE4_RECOVERY/name
        archive_name = f'reference/verified/stage4_robustness_recovered/{name}'
        provenance['files'][archive_name] = file_sha256(path)
        inputs.append((path, archive_name))
    pilot_config = json.loads((STAGE4_PILOT/'run_config.json').read_text(encoding='utf-8'))
    if (pilot_config.get('status') != 'validation_complete' or
            pilot_config.get('data_hashes') != stage1_hashes or
            pilot_config.get('complete_article_ids_sha256') != matched_config['complete_article_ids_sha256']):
        raise ValueError('Stage 4 pilot provenance mismatch')
    for name in ('run_config.json', 'validation_results.csv', 'robustness_comparison.csv'):
        path = STAGE4_PILOT/name
        archive_name = f'reference/verified/stage4_pilot_v24/{name}'
        provenance['files'][archive_name] = file_sha256(path)
        inputs.append((path, archive_name))
    snapshot = json.loads((STAGE4_SNAPSHOT/'snapshot_manifest.json').read_text(encoding='utf-8'))
    if (snapshot.get('status') != 'rendered_notebook_snapshot' or
            len(snapshot.get('models', [])) != 6 or snapshot.get('seeds') != [42, 43, 44]):
        raise ValueError('Stage 4 version 21 notebook snapshot incomplete')
    for name, digest in snapshot['files'].items():
        path = STAGE4_SNAPSHOT/name
        if file_sha256(path) != digest:
            raise ValueError(f'Stage 4 version 21 notebook snapshot changed: {path}')
    with (STAGE4_SNAPSHOT/'displayed_seed_summary.csv').open(encoding='utf-8', newline='') as stream:
        displayed = {row['Model']: row for row in csv.DictReader(stream)}
    with (STAGE4_RECOVERY/'robustness_summary.csv').open(encoding='utf-8', newline='') as stream:
        recovered_full = next(row for row in csv.DictReader(stream) if row['scenario'] == 'full')
    with (VERIFIED['stage4_sales_7974']/'seed_summary.csv').open(encoding='utf-8', newline='') as stream:
        sales_rows = {row['Model']: row for row in csv.DictReader(stream)}
    if (abs(float(displayed['fusion_full']['MAE_mean']) - float(recovered_full['MAE_mean'])) > 1e-5 or
            any(abs(float(displayed[model]['MAE_mean']) - float(sales_rows[model]['MAE_mean'])) > 1e-5
                for model in ('fusion_sales', 'sales_transformer'))):
        raise ValueError('Stage 4 version 21 displayed means conflict with verified later runs')
    for path in sorted(STAGE4_SNAPSHOT.iterdir()):
        archive_name = f'reference/verified/stage4_v21_snapshot/{path.name}'
        provenance['files'][archive_name] = file_sha256(path)
        inputs.append((path, archive_name))
    provenance['stage4_v21_notebook_sha256'] = snapshot['source_notebook_sha256']
    provenance['stage4_recovery_status'] = recovery['status']
    provenance['complete_article_ids_sha256'] = matched_config['complete_article_ids_sha256']
    payload = json.dumps(provenance, ensure_ascii=False, indent=2).encode('utf-8')
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(DESTINATION, 'w', compression=zipfile.ZIP_DEFLATED) as bundle:
        for path, name in inputs:
            bundle.write(path, name)
        bundle.writestr('reference/verified/manifest.json', payload)
    with zipfile.ZipFile(DESTINATION) as bundle:
        if bundle.testzip() is not None or set(bundle.namelist()) != ({name for _, name in inputs} | {'reference/verified/manifest.json'}):
            raise ValueError('Source archive failed validation')
    return DESTINATION


if __name__ == '__main__':
    print(package())
