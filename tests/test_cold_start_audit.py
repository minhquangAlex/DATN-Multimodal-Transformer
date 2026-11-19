"""Coverage audit: missing, unreadable and valid images are told apart."""
import json

import pandas as pd
from PIL import Image

from src.features.audit_cold_start_inputs import audit_cold_start_inputs


def _write_image(root, article_id):
    folder = root / article_id[:3]
    folder.mkdir(parents=True, exist_ok=True)
    Image.new('RGB', (8, 8), (10, 20, 30)).save(folder / f'{article_id}.jpg')


def test_audit_separates_missing_unreadable_and_valid_images(tmp_path):
    images = tmp_path / 'images'
    _write_image(images, '0100000001')
    (images / '010').mkdir(exist_ok=True)
    (images / '010' / '0100000002.jpg').write_bytes(b'not a jpeg')
    ids = ['0100000001', '0100000002', '0100000003']
    cohort = pd.DataFrame({'article_id': ids, 'split': ['val', 'val', 'test'], 'launch_week': ['2020-W20'] * 3,
                           'product_group_name': ['G'] * 3, 'in_embedding_sample': [True, True, True]})
    articles = pd.DataFrame({'article_id': ids, 'prod_name': ['a', 'b', 'c'], 'product_type_name': ['T'] * 3,
                             'product_group_name': ['G'] * 3, 'detail_desc': ['d', None, 'f'],
                             'colour_group_name': ['Black', 'Black', 'Red'], 'department_name': ['D'] * 3,
                             'section_name': ['S'] * 3, 'garment_group_name': ['W'] * 3})
    cohort.to_csv(tmp_path / 'cohort.csv', index=False)
    articles.to_csv(tmp_path / 'articles.csv', index=False)
    out = audit_cold_start_inputs(tmp_path / 'cohort.csv', tmp_path / 'articles.csv', images, tmp_path / 'out')
    rows = pd.read_csv(out / 'cold_start_input_audit.csv', dtype={'article_id': str}).set_index('article_id')
    assert rows.loc['0100000001', 'decode_status'] == 'ok'
    assert rows.loc['0100000002', 'decode_status'] == 'unreadable' and rows.loc['0100000002', 'image_exists']
    assert rows.loc['0100000003', 'decode_status'] == 'missing' and not rows.loc['0100000003', 'image_exists']
    summary = json.loads((out / 'cold_start_input_audit_summary.json').read_text(encoding='utf-8'))
    assert summary['images_in_directory'] == 2
    assert summary['all_launched_articles']['image_exists'] == 2 / 3
    assert summary['by_split']['val']['sample_decodable'] == 0.5
