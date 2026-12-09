# Giai đoạn 4 — Mô hình Transformer đa phương thức

**Trạng thái kiểm toán:** người dùng đã cung cấp archive gốc version 21 `stage4-20261023T021716Z_fe0e889f.zip` (SHA256 `b84dea1a213ce04f88984ac3361aa338d7a7fbc29cb595011cf3b0827a2c1b0e`). Archive có `run_config.json` trạng thái `complete`, 18 hàng test, 18 checkpoint, 18 tệp dự báo, lịch sử học và ba hình; mỗi tệp có SHA256 trong `results/stage4-v21-original/archive_manifest.json`. Cohort 7.974 sản phẩm, hash Stage 1 và metadata embedding khớp các run về sau. Ảnh chụp notebook tại `results/notebook-snapshots/stage4-v21/` chỉ giữ làm đối chiếu phụ. Pilot version 24 hoàn tất trên validation. Version 25 dừng sau seed 42; version 26 hoàn tất seed 43–44. Bảng độ nhạy test ba seed được ghép với recovery manifest và kiểm tra provenance. Run sales-only version 34 có manifest hoàn tất trên cùng cohort. Archive gốc cho run chính sáu cấu hình hiện đã được phục hồi đầy đủ; kết quả độ nhạy vẫn đến từ các run version 25–26 riêng.

## Mục tiêu

Đo xem Transformer hợp nhất token lịch sử bán hàng, ảnh và văn bản có cải thiện dự báo lượng bán quan sát trong hai tuần tới trên cùng tập và split hay không. Run chính so sánh **đầu vào đầy đủ**; phần đánh giá bổ sung che từng modality trên **cùng checkpoint** để đo độ nhạy khi đầu vào thiếu. Huấn luyện mô hình chịu thiếu modality thuộc Giai đoạn 5.

Thiết kế đầy đủ, phép so sánh và điều kiện hoàn thành nằm trong [kế hoạch Stage 4](stage4_plan.md).

## Phần đã triển khai

- `src/models/multimodal_transformer.py`: 12 token lịch sử có positional encoding, một token ảnh, một token văn bản; projection riêng vào 64 chiều, type embedding, `[CLS]`, Transformer Encoder và head hai bước dự báo. Cùng lớp hỗ trợ sales-only, sales+image, sales+text và full bằng cách **bỏ token ngoài cấu hình trước khi train**.
- `src/data/dataset.py`: tùy chọn `complete_modalities_only=True` chỉ giữ sản phẩm có cả hai cờ `image_available` và `text_available` sau khi xác minh bundle v2. Không sửa `selected_articles.csv` hay hash nguồn. Tất cả mô hình Stage 4 dùng đúng cùng tập được lọc.
- `src/pipeline/train_stage4.py`: sáu cấu hình so sánh, ba seed mặc định, checkpoint theo validation MAE, metric tổng/theo horizon/nhóm/độ thưa, dự báo từng mẫu và manifest lưu provenance. Smoke dùng vài batch; `validation_only=True` dùng toàn bộ train/validation, lưu `validation_results.csv` nhưng không đọc test; chỉ run chính mới xuất metric test.
- `robustness_comparison.csv`: năm kịch bản của `fusion_full` gồm đủ đầu vào, ảnh bằng vector 0, text bằng vector 0, cả ảnh và text bằng vector 0, và chỉ giữ nửa lịch sử gần nhất (6/12 tuần). Mọi hàng dùng checkpoint đã chọn bằng validation; pilot đánh giá trên validation, run chính đánh giá trên test. Cột `MAE_degradation_pct` so với hàng đủ đầu vào **cùng seed**. Token ảnh/text vẫn hiện diện với embedding 0; đây là độ bền trước che đầu vào, chưa phải learnable mask token hay modality dropout.
- `notebooks/04_multimodal_transformer.ipynb`: tìm đúng source, Stage 1 và embedding input; preflight, smoke, pilot một seed/bốn đối chứng/tối đa năm epoch, run chính và đóng gói archive trên Kaggle. Pilot và run chính yêu cầu GPU thực tế.
- `scripts/package_stage4_source.py`: tạo `artifacts/kaggle/source-stage4.zip` kèm manifest/hash để upload source Stage 4; không sửa gói Stage 1 v2 cũ.

Notebook có biểu đồ độ phủ embedding, số cửa sổ theo split, validation MAE pilot, train loss/validation MAE theo epoch (mean ± SD theo seed), so sánh MAE/RMSE test giữa các cấu hình và MAE theo horizon. Lịch sử còn ghi thời gian train/validation từng epoch; pilot lưu thời gian fit và bộ nhớ GPU đỉnh. Hình được tạo từ DataModule hoặc CSV của đúng run; `matplotlib` được khai báo trong `requirements-figures.txt`.

Preflight local đã xác nhận **7.974** sản phẩm đủ ảnh/văn bản và 534.258 / 87.714 / 87.714 cửa sổ train/validation/test từ artifact hiện có. Đây là kiểm định đầu vào, chưa phải chất lượng dự báo.

## Chạy local để kiểm tra cấu hình

```bash
python -m pytest -q tests/test_stage4.py
python -m src.pipeline.train_stage4 --models fusion_full --seeds 42 --epochs 2 --patience 2 --smoke
```

Lệnh smoke tạo một thư mục run có `status: smoke_complete`; checkpoint của nó chỉ chứng minh pipeline hoạt động và **không được dùng làm kết quả**. Trên Kaggle, bật GPU và chọn `RUN_MODE='pilot'` để đo trên đầy đủ train/validation mà chưa đọc test. Notebook tổng hợp gắn ba dataset: source thống nhất `hm-datn-source-combined-v1`, Stage 1 v2 và embedding 8k, cùng H&M competition.

Tạo lại gói source sau mỗi lần sửa mã:

```bash
python scripts/package_stage4_source.py
```

Source thống nhất và notebook tổng hợp đã được cập nhật lên Kaggle. Phiên notebook 16 chạy smoke và pilot trên GPU T4, còn các cell Giai đoạn 1–3 giữ nguyên và không chạy lại bước tốn tài nguyên.

## Pilot GPU đã hoàn tất

Run `20261022T135803Z_92e5e5ff` có `status: validation_complete`, `device: cuda`, một seed 42, tối đa năm epoch, toàn bộ train/validation của **7.974** sản phẩm đủ ba nguồn. Pilot không đọc test; các số sau là MAE validation trong đơn vị lượng bán gốc, lấy từ `validation_results.csv` của run này.

| Mô hình | Epoch tốt nhất | MAE validation | Thời gian fit (giây) |
| --- | ---: | ---: | ---: |
| Transformer chỉ chuỗi | 4 | 1,4214 | 185,8 |
| MLP đa phương thức | 2 | 1,4318 | 81,2 |
| Fusion Transformer chỉ chuỗi | 5 | 1,4332 | 188,0 |
| Fusion Transformer đủ ba nguồn | 5 | 1,4120 | 199,1 |

Tổng thời gian run pilot là khoảng 654 giây. Chênh lệch MAE validation của fusion đủ ba nguồn so với Transformer chỉ chuỗi là khoảng 0,0094 (0,66%) trong **một seed**. Đây là tín hiệu ban đầu để tiếp tục run chính, chưa phải kết luận về test hoặc độ ổn định qua ba seed. Artifact được lưu ở `artifacts/kaggle/stage4-pilot-v16/results/stage4/20261022T135803Z_92e5e5ff/` trên máy local.

## Kiểm tra run trước khi đưa vào báo cáo

Chỉ dùng run có `run_config.json` ghi `status: complete`, đủ sáu model và seed `42, 43, 44`, số sản phẩm sau lọc được ghi nhận, metadata/hash và split khớp. Bảng phải lấy từ `seed_summary.csv` và `detailed_metrics.csv`; hình lấy từ cùng các CSV. Cần đối chiếu `complete_article_ids_sha256` để bảo đảm các cấu hình được so trên cùng tập. Stage 3 trên 8.000 sản phẩm chỉ làm mốc bối cảnh vì tập Stage 4 dự kiến là 7.974 sản phẩm đủ ảnh/văn bản.

Archive gốc version 21 có 18 hàng test. MAE trung bình ba seed: `fusion_sales` 0,9245; `sales_transformer` 0,9249; `fusion_full` 0,9270; `fusion_sales_image` 0,9305; `fusion_sales_text` 0,9308; `multimodal_mlp` 0,9528. Vì chênh lệch giữa `fusion_full` và sales-only nhỏ hơn dao động theo seed, hiện chưa có bằng chứng cải thiện MAE nhờ ảnh/text. Các giá trị được đối chiếu với `run_config.json`, CSV test và checkpoint gốc của version 21.

Đánh giá che đầu vào ở version 24–25 là **đo độ bền của checkpoint đã huấn luyện với đủ dữ liệu**. Dù thiếu modality làm giảm hoặc tăng MAE, kết quả đó không chứng minh mô hình đã học cơ chế tự bù thông tin. Giai đoạn 5 vẫn cần huấn luyện với modality dropout hoặc mask token học được và so sánh lại bằng cùng protocol.

## Pilot che modality trên validation

Notebook tổng hợp version 24, run `20261023T090541Z_f2031d1e`, có `status: validation_complete`, một seed 42 và 7.974 sản phẩm. Bảng sau lấy trực tiếp từ `robustness_comparison.csv`; % tăng MAE được tính so với `full` của **cùng checkpoint**. Test không được đọc trong pilot này.

| Kịch bản | MAE validation | Tăng MAE |
| --- | ---: | ---: |
| Đủ dữ liệu | 1,4120 | 0,00% |
| Thiếu ảnh | 1,4336 | 1,53% |
| Thiếu text | 1,4277 | 1,11% |
| Thiếu ảnh và text | 1,4689 | 4,03% |
| Chỉ giữ 6/12 tuần lịch sử | 1,4285 | 1,17% |

Các số trên là pilot một seed nên chưa thể kết luận độ ổn định. Run test version 25 bị giới hạn bởi `kaggle kernels push -t 900` khi đang train seed 43. Seed 42 đã ghi đủ năm kịch bản; `run_config.json` của run bị hủy vẫn ghi `running`. Script đồng bộ đã tăng timeout mặc định lên 7.200 giây; version 26 chỉ chạy seed 43–44 và có `status: complete`. `scripts/merge_stage4_robustness.py` đã kiểm tra cùng hash dữ liệu, embedding, tập sản phẩm, source và protocol trước khi ghép 15 hàng. File `recovery_manifest.json` ghi cả hai run nguồn; không mô tả đây là một run Kaggle duy nhất.

## Kết quả che modality trên tập test, ba seed

Bảng dưới dùng run `20261023T091952Z_10d07159` (seed 42, hoàn tất từng hàng trước khi timeout) và run `20261023T094200Z_e347b79c` (seed 43–44, `status: complete`). `MAE ± SD` là độ lệch giữa ba seed; cột tăng MAE là trung bình của **ba tỷ lệ suy giảm ghép cặp theo seed** so với `full` tương ứng.

| Kịch bản | MAE ± SD | RMSE trung bình | wMAPE trung bình | Tăng MAE ± SD |
| --- | ---: | ---: | ---: | ---: |
| Đủ dữ liệu | 0,9270 ± 0,0142 | 6,5222 | 55,65% | 0,00% |
| Thiếu ảnh | 0,9448 ± 0,0365 | 7,2477 | 56,71% | 1,89 ± 2,57% |
| Thiếu text | 0,9571 ± 0,0373 | 7,0476 | 57,46% | 3,23 ± 2,52% |
| Thiếu ảnh và text | 0,9917 ± 0,0454 | 7,8936 | 59,53% | 6,96 ± 3,92% |
| Chỉ giữ 6/12 tuần lịch sử | 0,9918 ± 0,0111 | 6,4114 | 59,54% | 7,00 ± 0,56% |

Ở seed 43, che ảnh làm MAE **giảm 1,06%**; vì vậy ảnh không tạo lợi ích ổn định trên mọi seed. MAE của `full` ở cả ba seed khớp chính xác output version 21. Kết quả cho thấy checkpoint hiện tại nhạy nhất với mất cả ảnh/text hoặc nửa lịch sử theo MAE. Việc RMSE của kịch bản lịch sử ngắn thấp hơn `full` dù MAE cao hơn cho thấy hai metric nhấn mạnh những lỗi khác nhau; không được chọn mô hình dựa trên một metric riêng lẻ.

Đây là phép che vector/histories **sau huấn luyện**. Token ảnh và text vẫn tồn tại trong Transformer với projection bias/type embedding; lịch sử bị cắt được điền 0, không có mask attention học được. Giai đoạn 5 cần huấn luyện với modality dropout hoặc mask token học được rồi đánh giá lại cùng năm kịch bản để kiểm tra khả năng chịu thiếu dữ liệu thực sự.
