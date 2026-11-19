# Truy nguyên notebook Kaggle và mã nguồn

Tài liệu này ghi lại kết quả rà soát notebook `DATN_Notebook` (Kaggle version 50) so với `src/` và báo cáo. Không notebook hay artifact nào bị sửa trong lượt rà soát này.

## 1. Bản notebook nào là bản dùng để ra số liệu

| Bản | Đường dẫn | Output | Ghi chú |
|:--|:--|:--|:--|
| Tải về từ Kaggle (version 50) | `notebooks/datn-notebook.ipynb` | Có (1,7 MB, 39 cell code, execution count 1–39 tuần tự, không có output lỗi) | **Nguồn của các số liệu trong báo cáo.** |
| Bản đồng bộ lên Kaggle | `integrations/kaggle/datn-notebook/datn-notebook.ipynb` | Đã xóa output (104 KB) | Dùng để đẩy lên Kaggle. |

Hai bản có cùng 81 cell và **cùng mã nguồn trong mọi cell trừ cell 79**: bản tải về có `RUN_TEMPORAL_PILOT = True` (đúng với lần chạy version 50), bản đồng bộ có `False`. Markdown của mục "Backtest hồi cứu" nói mặc định chỉ chạy preflight CPU, nên nếu chạy lại bản trong `notebooks/` cần đặt cờ này về `False` trước.

Mặc định mọi cờ `RUN_STAGE*` là `False`: các mục Giai đoạn 3–5 **phát lại** bảng, lịch sử học và hình đã lưu từ các dataset input (v21, v33, v34, v35, backtest), không huấn luyện lại. "Chạy từ trên xuống" vì vậy chỉ kiểm tra được việc phát lại và kiểm hash, không kiểm tra được huấn luyện.

## 2. Đường dẫn

Notebook dùng `/kaggle/input/...` (các dataset `alexnguyen147/hm-datn-source-combined-v1`, `hm-datn-stage4-v21-full-output`, `hm-stage5-v33-checkpoints`, `hm-datn-stage5-v35-predictions`, `hm-datn-temporal-folds-v1`) và `/kaggle/working/...` cho đầu ra. Không có đường dẫn tuyệt đối của máy cá nhân. Hai dạng đường dẫn dataset (có và không có `datasets/<user>/`) được thử và phải khớp đúng một kết quả, nếu không notebook dừng. Các dataset này là private nên người khác không chạy lại được nếu không có quyền.

Notebook chỉ định nghĩa inline một hàm (`verified_run`, cell 17); phần còn lại gọi `src.*`, nên ít trùng lặp logic với `src/`.

## 3. Mã nguồn đã chạy so với `src/` hiện tại

`run_config.json` của mỗi run lưu SHA-256 của các file `src/` lúc chạy. Đối chiếu với `src/` hiện tại (không phân biệt kiểu xuống dòng):

| Run | File `src/` khác hash lúc chạy | File mới (không có lúc chạy) |
|:--|:--|:--|
| Stage 4 v21 (`20261023T021716Z_fe0e889f`) | `data/select_articles.py`, `features/extract_embeddings.py`, `models/multimodal_transformer.py`, `pipeline/train_stage4.py`, `utils/paths.py`, `utils/trainer.py` | `features/subset_embeddings.py`, `pipeline/evaluate_*`, `summarize_stage5_final.py`, `train_stage5.py`, `prepare_temporal_backtest.py`, `run_temporal_backtest.py` |
| Stage 5 v35 (`20261024T171736Z_df04f7c9`) | `data/select_articles.py`, `features/extract_embeddings.py`, `pipeline/train_stage5.py`, `utils/paths.py` | `features/subset_embeddings.py`, `pipeline/evaluate_matched_baselines.py`, `evaluate_paired_evidence.py`, `prepare_temporal_backtest.py`, `run_temporal_backtest.py` |

Đánh giá mức ảnh hưởng (là suy luận, không phải diff nội dung vì không còn bản sao mã lúc chạy):

- **Kiến trúc không đổi.** Tất cả checkpoint Stage 4 v21 (seed 42: `fusion_full`, `fusion_sales`, `fusion_sales_image`, `fusion_sales_text`) và checkpoint Mask học được của Stage 5 nạp được vào `MultimodalSalesTransformer` hiện tại với `strict=True`, số tham số khớp `run_config.json` (143.394; 143.586 cho Mask học được).
- **`trainer.py`:** so với commit đầu, các thay đổi chưa commit chỉ thêm tham số `train_dropout` (mặc định rỗng), xử lý `history_mask` và ghi thời gian từng epoch; không đổi hành vi khi không dùng dropout. Thời điểm sửa (24/10) sau run v21 (23/10).
- **`multimodal_transformer.py`, `train_stage4.py`:** sửa ngày 23/10 (sau run v21 buổi sáng); chưa thể xác nhận nội dung đã đổi gì ngoài việc checkpoint vẫn khớp.
- **`select_articles.py`, `extract_embeddings.py`, `paths.py`:** là các file xử lý dữ liệu và đường dẫn; kết quả đã lưu trong `processed_data/v2` và `embeddings/v2` được kiểm bằng hash trong metadata, không tạo lại trong notebook.
- README đã ghi nhận một số hash mã nguồn hiện tại khác mã lúc chạy version 21; kết quả ở trên cho biết cụ thể là sáu file.

Khuyến nghị: không tạo lại số liệu Stage 4–5 bằng mã hiện tại và coi `reference/verified/` (có manifest và hash) là nguồn; khi cần chứng minh tái lập bằng mã hiện tại, huấn luyện lại một seed và so với `seed_summary.csv`.

Lưu ý khác về tái lập: `embeddings/v2/metadata.json` ghi embedding được trích với `transformers 5.0.0` và `sentence-transformers 5.4.1`, còn `image_revision_resolved` của CLIP là `null` (revision `main` chưa được ghim). `requirements-extraction.txt` đã được chỉnh khớp phiên bản này.

## 4. Rà soát markdown so với nội dung cell

Markdown nhìn chung mô tả đúng cell và khớp số liệu đã sửa trong báo cáo (ví dụ p = 0,3 là "ứng viên cần kiểm chứng", test đã dùng lại, backtest chỉ là hồi cứu). Đề xuất sửa nhỏ, **chưa áp dụng** vì cần giữ nguyên output notebook đã tải về:

1. Cell 0: "Notebook tổng hợp năm giai đoạn" nhưng notebook còn có mục backtest hồi cứu (pilot); nên ghi "năm giai đoạn và backtest hồi cứu (mới ở mức pilot)".
2. Cell 79: cờ `RUN_TEMPORAL_PILOT` lệch giữa hai bản (mục 1) và lệch với markdown cell 78.
3. Cell 15: nêu nguồn là `results/v2/stage3_full_baselines_ablation/seed_summary.csv` (thư mục cục bộ, không đưa lên git); bản đã xác minh nằm ở `reference/verified/stage3_8000/seed_summary.csv`.
4. Bảng Giai đoạn 3 trong notebook dùng 8.000 sản phẩm và không so trực tiếp với Giai đoạn 4 (7.974); cell 16 đã nói rõ. Báo cáo đã chép lại cách tách này.

## 5. Đánh giá mô hình trong notebook

- Metric: MAE là chính (lượng bán gốc), kèm RMSE, wMAPE, sMAPE; sMAPE có SD rất lớn ở một số mô hình nên không nên dùng làm bằng chứng.
- Baseline: Zero, Last Value, Moving Average 4, Seasonal Naive 52; Stage 3 còn có Linear, MLP, LSTM.
- Phương sai: ba seed (42, 43, 44) và SD theo seed; CI bootstrap tính riêng từng seed, không gộp.
- Rò rỉ dữ liệu: không fit scaler/encoder; chỉ `log1p`; split theo ngày; chọn mẫu sản phẩm chỉ từ giai đoạn train; checkpoint chọn theo validation. Test đã được dùng lại nhiều lần nên mọi so sánh Stage 4–5 là thăm dò.
