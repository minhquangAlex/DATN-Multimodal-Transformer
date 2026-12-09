"""Stage 5 missing-modality ablation on the fixed Stage 4 complete-case cohort."""
from pathlib import Path
import json

from src.pipeline.train_stage4 import run_stage4


EXPERIMENTS = {
    'full_training': ('zero', {}),
    'dropout_zero': ('zero', {'image': .2, 'text': .2, 'history': .2}),
    'dropout_learned': ('learned', {'image': .2, 'text': .2, 'history': .2}),
}


def run_stage5(*, processed_data_dir, embeddings_dir, output_dir='results/stage5',
               experiments=tuple(EXPERIMENTS), seeds=(42, 43, 44),
               epochs=30, patience=5, batch_size=256, validation_only=False,
               smoke=False, require_gpu=True):
    """Run each protocol independently; all use the same Stage 4 data and split."""
    experiments = tuple(experiments)
    unknown = set(experiments) - set(EXPERIMENTS)
    if not experiments or unknown or len(experiments) != len(set(experiments)):
        raise ValueError(f'Choose unique Stage 5 experiments from {tuple(EXPERIMENTS)}')
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    runs = {}
    for name in experiments:
        strategy, dropout = EXPERIMENTS[name]
        runs[name] = str(run_stage4(
            processed_data_dir=processed_data_dir, embeddings_dir=embeddings_dir,
            output_dir=output/name, models=('fusion_full',), seeds=seeds,
            epochs=epochs, patience=patience, batch_size=batch_size,
            validation_only=validation_only, smoke=smoke, require_gpu=require_gpu,
            stage=5, missing_strategy=strategy, train_dropout=dropout,
        ))
        (output/'stage5_runs.json').write_text(
            json.dumps({'experiments': runs, 'seeds': list(seeds),
                        'validation_only': validation_only, 'smoke': smoke}, indent=2),
            encoding='utf-8')
    return runs
