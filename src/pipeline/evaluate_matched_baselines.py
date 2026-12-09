"""Evaluate deterministic sales baselines on the verified multimodal cohort."""

from datetime import datetime, timezone
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import file_sha256, write_json
from src.data.dataset import HMDataModule
from src.utils.metrics import evaluate_all_metrics


def evaluate_matched_baselines(processed_data_dir, embeddings_dir, output_dir,
                               seq_len=12, pred_len=2):
    """Use the Stage 4/5 articles and test origins without fitting a model.

    Seasonal naive is supplementary: it sees the value from 52 weeks earlier,
    whereas the other baselines and learned models use a 12-week input window.
    """
    processed, embeddings, output = map(Path, (processed_data_dir, embeddings_dir, output_dir))
    dm = HMDataModule(
        dataset_index_path=processed/'dataset_index.csv',
        image_emb_path=embeddings/'image/image_embeddings.pt',
        text_emb_path=embeddings/'text/text_embeddings.pt',
        metadata_path=embeddings/'metadata.json',
        seq_len=seq_len, pred_len=pred_len, use_embeddings=True,
        require_full=False, complete_modalities_only=True,
    )
    dm.setup()
    ds = dm.test_dataset
    if min(ds.origins) < 52:
        raise ValueError('Seasonal naive needs 52 observed weeks before each test origin')
    article_ids = ds.article_ids
    cohort_sha = hashlib.sha256('\n'.join(article_ids).encode('utf-8')).hexdigest()
    manifest = {
        'status': 'running', 'stage': 3, 'evaluation_scope': 'held_out_test',
        'protocol': 'deterministic_matched_cohort',
        'cohort': 'both verified image and text embeddings',
        'article_count': len(article_ids), 'complete_article_ids_sha256': cohort_sha,
        'seq_len': seq_len, 'pred_len': pred_len, 'split_summary': dm.split_summary,
        'data_hashes': {name: file_sha256(processed/name) for name in
                        ('selected_articles.csv', 'dataset_index.csv', 'stage1_summary.json')},
        'embedding_metadata_sha256': file_sha256(embeddings/'metadata.json'),
        'method_note': 'seasonal_naive_52 uses 52-week lag; other methods use at most 12 weeks',
        'created_utc': datetime.now(timezone.utc).isoformat(),
    }
    output.mkdir(parents=True, exist_ok=True)
    write_json(output/'run_config.json', manifest)
    rows = []
    try:
        sales = ds.sales.astype(np.float64, copy=False)
        for name in ('zero', 'last_value', 'moving_average_4', 'seasonal_naive_52'):
            actuals, predictions = [], []
            for origin in ds.origins:
                actual = sales[:, origin:origin+pred_len]
                if name == 'zero':
                    pred = np.zeros_like(actual)
                elif name == 'last_value':
                    pred = np.repeat(sales[:, origin-1:origin], pred_len, axis=1)
                elif name == 'moving_average_4':
                    pred = np.repeat(sales[:, origin-4:origin].mean(axis=1, keepdims=True),
                                     pred_len, axis=1)
                else:
                    pred = sales[:, origin-52:origin-52+pred_len]
                actuals.append(actual)
                predictions.append(pred)
            true = np.concatenate(actuals, axis=0)
            pred = np.concatenate(predictions, axis=0)
            rows.append({'Model': name, 'protocol': manifest['protocol'],
                         'scenario': 'full', 'history_weeks': 52 if name == 'seasonal_naive_52' else seq_len,
                         **evaluate_all_metrics(true, pred), 'n_predictions': true.size})
        result = pd.DataFrame(rows)
        result.to_csv(output/'matched_baselines.csv', index=False)
        manifest['status'] = 'complete'
        manifest['result_sha256'] = file_sha256(output/'matched_baselines.csv')
        return output
    except Exception as exc:
        manifest.update(status='failed', error=str(exc))
        raise
    finally:
        write_json(output/'run_config.json', manifest)
