"""Image and text coverage audit for the cold-start cohort (no model is run).

Existence is checked for every launched article; full decoding is checked for the
embedding sample only, which is what extraction would encode.
"""
import argparse
import os
import time
from pathlib import Path

import pandas as pd

from src.config import write_json
from src.data.select_articles import build_text_for_embedding, clean_text
from src.features.extract_embeddings import audit_images, image_path

TEXT_COLUMNS = ('prod_name', 'product_type_name', 'product_group_name', 'detail_desc')
ENRICHED_COLUMNS = ('colour_group_name', 'department_name', 'section_name', 'garment_group_name')


def base_and_enriched_text(frame):
    """Current Stage 2 text, and the same text with colour, department, section and garment group."""
    base = frame.apply(build_text_for_embedding, axis=1)
    extra = frame[list(ENRICHED_COLUMNS)].fillna('').agg('. '.join, axis=1)
    return base, base + '. ' + extra


def count_image_files(images_dir):
    return sum(len(files) for _, _, files in os.walk(images_dir))


def audit_cold_start_inputs(cohort_csv, articles_csv, images_dir, output_dir, decode_sample=True):
    started = time.time()
    images_dir, output = Path(images_dir), Path(output_dir)
    if not images_dir.is_dir():
        raise FileNotFoundError(f'Image directory does not exist: {images_dir}')
    output.mkdir(parents=True, exist_ok=True)
    cohort = pd.read_csv(cohort_csv, dtype={'article_id': str})
    articles = pd.read_csv(articles_csv, dtype={'article_id': str}).drop_duplicates('article_id')
    frame = cohort.merge(articles.drop(columns=['product_group_name']), on='article_id', how='left', validate='one_to_one')
    if frame.prod_name.isna().all():
        raise ValueError('Cohort articles were not found in articles.csv')
    frame['image_exists'] = [image_path(images_dir, key).is_file() for key in frame.article_id]
    frame['decode_status'] = ''
    if decode_sample:
        sample = frame[frame.in_embedding_sample][['article_id']].assign(text_available=True)
        decoded = audit_images(sample, images_dir).set_index('article_id').image_status
        mask = frame.in_embedding_sample
        frame.loc[mask, 'decode_status'] = frame.loc[mask, 'article_id'].map(decoded).to_numpy()
    frame['text_available'] = frame.apply(lambda row: any(clean_text(row.get(c)) for c in TEXT_COLUMNS), axis=1)
    frame['text_base'], frame['text_enriched'] = base_and_enriched_text(frame)

    keep = ['article_id', 'split', 'launch_week', 'product_group_name', 'in_embedding_sample',
            'image_exists', 'decode_status', 'text_available']
    frame[keep].to_csv(output / 'cold_start_input_audit.csv', index=False)

    def coverage(part):
        row = {'articles': int(len(part)), 'image_exists': float(part.image_exists.mean()),
               'text_available': float(part.text_available.mean())}
        sampled = part[part.in_embedding_sample]
        row['embedding_sample'] = int(len(sampled))
        if decode_sample and len(sampled):
            row['sample_decodable'] = float((sampled.decode_status == 'ok').mean())
            row['sample_status'] = sampled.decode_status.value_counts().to_dict()
        row['sample_distinct_text_base'] = int(sampled.text_base.nunique())
        row['sample_distinct_text_enriched'] = int(sampled.text_enriched.nunique())
        return row

    by_group = {f'{split}/{group}': coverage(part)
                for (split, group), part in frame.groupby(['split', 'product_group_name'], dropna=False)
                if len(part) >= 50}
    summary = {
        'images_in_directory': count_image_files(images_dir),
        'by_split': {split: coverage(part) for split, part in frame.groupby('split')},
        'all_launched_articles': coverage(frame),
        'by_split_and_group_min_50_articles': by_group,
    }
    write_json(output / 'cold_start_input_audit_summary.json', summary)
    write_json(output / 'run_config.json', {
        'status': 'complete', 'stage': 'cold_start_input_audit', 'decode_sample': decode_sample,
        'cohort_csv': str(cohort_csv), 'elapsed_seconds': time.time() - started,
        'note': 'existence for all launched articles; decoding only for in_embedding_sample; no embedding computed'})
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cohort-csv', required=True)
    parser.add_argument('--articles-csv', required=True)
    parser.add_argument('--images-dir', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--no-decode', action='store_true')
    args = parser.parse_args()
    print(audit_cold_start_inputs(args.cohort_csv, args.articles_csv, args.images_dir,
                                  args.output_dir, not args.no_decode))


if __name__ == '__main__':
    main()
