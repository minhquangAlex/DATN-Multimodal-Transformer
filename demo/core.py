"""Nạp checkpoint đã lưu và dự báo cho demo. Không huấn luyện, không ghi vào results/."""
import sys
import tempfile
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import default_collate

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data.dataset import HMDataModule  # noqa: E402
from src.pipeline.evaluate_missing_gaps import SEEDS, _config, _run_dir  # noqa: E402
from src.pipeline.train_stage4 import _model  # noqa: E402
from src.utils.trainer import BaseTrainer  # noqa: E402
from src.config import file_sha256  # noqa: E402

STAGE4 = ROOT / 'results/stage4-v21-original/20261023T021716Z_fe0e889f'
STAGE5 = ROOT / 'results/stage5-v33/extracted/full'
P03 = ROOT / 'results/stage5-v35/extracted/training'
SUMMARY_CSV = ROOT / 'results/missing_gaps_v1/metrics_summary.csv'
PROCESSED, EMBEDDINGS = ROOT / 'processed_data/v2', ROOT / 'embeddings/v2'

# tên hiển thị -> (khóa trong metrics_summary.csv, thư mục run, kiến trúc)
MODELS = {
    'Chỉ chuỗi bán (Fusion Sales)': ('fusion_sales', STAGE4, 'fusion_sales'),
    'Đa phương thức, không Dropout': ('full_training', STAGE5 / 'full_training', 'fusion_full'),
    'Dropout p=0.2': ('dropout_zero', STAGE5 / 'dropout_zero', 'fusion_full'),
    'Dropout p=0.3': ('dropout_zero_p03', P03, 'fusion_full'),
    'Mask học được p=0.2': ('dropout_learned', STAGE5 / 'dropout_learned', 'fusion_full'),
}


def verify_required_artifacts():
    """Kiểm tra sự tồn tại của dữ liệu, embedding và các thư mục checkpoint cục bộ."""
    required = [
        PROCESSED / 'selected_articles.csv',
        PROCESSED / 'dataset_index.csv',
        PROCESSED / 'stage1_summary.json',
        EMBEDDINGS / 'metadata.json',
        EMBEDDINGS / 'image/image_embeddings.pt',
        EMBEDDINGS / 'text/text_embeddings.pt',
        SUMMARY_CSV,
        STAGE4,
        *(directory for _, directory, _ in MODELS.values()),
    ]
    missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
    if missing:
        joined = '\n  - '.join(missing)
        raise FileNotFoundError(
            'Thiếu dữ liệu hoặc checkpoint thực nghiệm để chạy hệ thống minh họa:\n'
            f'  - {joined}\n'
            'Hãy giải nén các artifact dữ liệu (processed_data/v2, embeddings/v2) và kết quả '
            '(results/stage4-v21-original, results/stage5-v33, results/stage5-v35, results/missing_gaps_v1) '
            'vào thư mục gốc của dự án trước khi khởi chạy.'
        )


def load_data():
    verify_required_artifacts()
    dm = HMDataModule(
        dataset_index_path=PROCESSED / 'dataset_index.csv',
        image_emb_path=EMBEDDINGS / 'image/image_embeddings.pt',
        text_emb_path=EMBEDDINGS / 'text/text_embeddings.pt',
        metadata_path=EMBEDDINGS / 'metadata.json', seq_len=12, pred_len=2,
        batch_size=2048, use_embeddings=True, complete_modalities_only=True)
    dm.setup()
    return dm


def load_models(dm):
    """{tên: [trainer của seed 42, 43, 44]}; dừng nếu run không khớp dữ liệu hiện tại."""
    verify_required_artifacts()
    hashes = {n: file_sha256(PROCESSED / n) for n in
              ('selected_articles.csv', 'dataset_index.csv', 'stage1_summary.json')}
    embedding_hash = file_sha256(EMBEDDINGS / 'metadata.json')
    scratch = Path(tempfile.gettempdir()) / 'datn-demo-scratch'
    scratch.mkdir(parents=True, exist_ok=True)
    models = {}
    for label, (_, directory, architecture) in MODELS.items():
        run = _run_dir(directory)
        config = _config(run, hashes, embedding_hash)
        trainers = []
        for seed in SEEDS:
            model = _model(architecture, dm, 12, 2, missing_strategy=config.get('missing_strategy', 'zero'))
            path = run / 'checkpoints' / f'seed{seed}' / f'best_{architecture}.pt'
            model.load_state_dict(torch.load(path, map_location='cpu', weights_only=True)['model_state_dict'])
            trainers.append(BaseTrainer(model, device='cpu', checkpoint_dir=scratch, model_name=architecture))
        models[label] = trainers
    return models


def predict(trainers, batches, scenario):
    """Dự báo của từng seed, shape (3, số mẫu, 2), đơn vị lượng bán."""
    return np.stack([trainer.predict(batches, scenario)[1] for trainer in trainers])


def one_sample(dataset, article_index, origin_index):
    sample = dataset[origin_index * len(dataset.article_ids) + article_index]
    return sample, [default_collate([sample])]
