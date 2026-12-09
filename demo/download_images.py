"""Tải ảnh các sản phẩm bán chạy (theo giai đoạn train) về demo/images, chỉ để dùng cục bộ.

    python demo/download_images.py [số ảnh mỗi nhóm]
"""
import sys
from pathlib import Path

import pandas as pd
from kaggle.api.kaggle_api_extended import KaggleApi

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'demo/images'
per_group = int(sys.argv[1]) if len(sys.argv) > 1 else 12

articles = pd.read_csv(ROOT / 'processed_data/v2/selected_articles.csv', dtype={'article_id': str})
sizes = articles.product_group_name.value_counts()
articles = articles[articles.product_group_name.isin(sizes[sizes >= 50].index)]
chosen = articles.sort_values('total_transactions', ascending=False).groupby('product_group_name').head(per_group)

api = KaggleApi()
api.authenticate()
OUT.mkdir(exist_ok=True)
failed = []
for number, key in enumerate(chosen.article_id, 1):
    target = OUT / f'{key}.jpg'
    if target.is_file():
        continue
    try:
        api.competition_download_file('h-and-m-personalized-fashion-recommendations',
                                      f'images/{key[:3]}/{key}.jpg', path=str(OUT), quiet=True)
        if not target.read_bytes().startswith(b'\xff\xd8'):   # không phải JPEG
            target.unlink()
            raise ValueError('tệp tải về không phải ảnh JPEG')
    except Exception as error:
        failed.append((key, str(error)[:120]))
        if len(failed) >= 5 and number == len(failed):
            break   # lỗi ngay từ đầu: dừng thay vì gọi lặp
    if number % 25 == 0:
        print(f'{number}/{len(chosen)}', flush=True)

files = list(OUT.glob('*.jpg'))
print(f'{len(files)} ảnh, {sum(f.stat().st_size for f in files) / 1e6:.1f} MB; lỗi {len(failed)}', failed[:3])
