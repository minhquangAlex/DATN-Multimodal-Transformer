"""CLIP image and MiniLM text embeddings for the cold-start embedding sample.

Reuses the Stage 2 extractor and its fail-closed validation. Text is the Stage 2
text enriched with colour, department, section and garment group, because the
Stage 2 text is identical for many products. Up to 1% of images may be missing;
those get explicit zero placeholders and an availability flag.
"""
import argparse
import time
from pathlib import Path

import pandas as pd

from src.config import file_sha256, write_json
from src.features.audit_cold_start_inputs import base_and_enriched_text
from src.features.extract_embeddings import extract_embeddings


def build_selected_articles(cohort_csv, articles_csv, subset='sample'):
    cohort = pd.read_csv(cohort_csv, dtype={'article_id': str})
    articles = pd.read_csv(articles_csv, dtype={'article_id': str}).drop_duplicates('article_id')
    if subset == 'sample':
        sample = cohort[cohort.in_embedding_sample]
    elif subset == 'train_extension':  # remaining training articles, outside the stratified sample
        sample = cohort[(cohort.split == 'train') & ~cohort.in_embedding_sample]
    else:
        raise ValueError(f'Unknown subset: {subset}')
    frame = sample.merge(articles.drop(columns=['product_group_name']), on='article_id', how='left', validate='one_to_one')
    if frame.prod_name.isna().any():
        raise ValueError('Some embedding-sample articles are missing from articles.csv')
    _, enriched = base_and_enriched_text(frame)
    selected = pd.DataFrame({'article_id': frame.article_id, 'split': frame.split,
                             'launch_week': frame.launch_week, 'product_group_name': sample.product_group_name.to_numpy(),
                             'text_for_embedding': enriched, 'text_available': True})
    if selected.article_id.duplicated().any() or not selected.article_id.str.fullmatch(r'\d{10}').all():
        raise ValueError('Embedding sample must have unique 10-digit article IDs')
    return selected


def extract_cold_start_embeddings(cohort_csv, articles_csv, images_dir, output_dir, batch_size=64,
                                  max_missing_image_fraction=0.01, subset='sample'):
    started = time.time()
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    selected = build_selected_articles(cohort_csv, articles_csv, subset)
    selected_path = output / 'selected_articles.csv'
    selected.to_csv(selected_path, index=False)
    report = extract_embeddings(selected_path, images_dir, output / 'embeddings', batch_size,
                                max_missing_image_fraction=max_missing_image_fraction)
    write_json(output / 'run_config.json', {
        'status': 'complete', 'stage': 'cold_start_embeddings', 'subset': subset, 'articles': int(len(selected)),
        'per_split': selected.split.value_counts().to_dict(),
        'max_missing_image_fraction': max_missing_image_fraction, 'validation_report': report,
        'selected_articles_sha256': file_sha256(selected_path),
        'text': 'Stage 2 text enriched with colour, department, section and garment group',
        'elapsed_seconds': time.time() - started})
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cohort-csv', required=True)
    parser.add_argument('--articles-csv', required=True)
    parser.add_argument('--images-dir', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--batch-size', type=int, default=64)
    parser.add_argument('--subset', choices=['sample', 'train_extension'], default='sample')
    args = parser.parse_args()
    print(extract_cold_start_embeddings(args.cohort_csv, args.articles_csv, args.images_dir,
                                        args.output_dir, args.batch_size, subset=args.subset))


if __name__ == '__main__':
    main()
