# Giai đoạn 5 — quy trình đánh giá cuối

Notebook Kaggle: [DATN_Notebook](https://www.kaggle.com/code/alexnguyen147/datn-notebook), từ version 35. Mã notebook nằm trong `notebooks/05_missing_modalities.ipynb` và bản tổng hợp `integrations/kaggle/datn-notebook/datn-notebook.ipynb`. Phần 6 chạy độc lập với các cờ huấn luyện Giai đoạn 1–4 và các cell follow-up version 34; các cờ đó đã tắt.

Khi dựng lại notebook, chạy `python scripts/prepare_stage5_followup_notebook.py` rồi `python scripts/prepare_stage5_final_notebook.py`. Gói source và hai bảng tham chiếu được tạo bằng `python scripts/package_stage5_final_source.py` trước khi cập nhật dataset riêng tư trên Kaggle.

## Câu hỏi và mốc so sánh

1. Khi che ảnh, văn bản, cả hai hoặc một phần lịch sử, MAE/RMSE/wMAPE thay đổi bao nhiêu so với đủ đầu vào của **chính checkpoint và seed đó**?
2. Huấn luyện với modality dropout có giảm mức suy giảm so với `full_training` trên cùng sản phẩm, tuần và horizon không?
3. Khi đủ dữ liệu hoặc thiếu ảnh/văn bản, mô hình fusion có tốt hơn đối chứng chỉ dùng doanh số trên cùng 7.974 sản phẩm không?

Version 33 cung cấp `full_training`, `dropout_zero` p=0,2 và `dropout_learned` p=0,2, mỗi cấu hình ba seed 42/43/44. Version 34 cung cấp validation ablation, đối chứng doanh số, tỷ lệ thiếu và dự báo theo kịch bản. Ứng viên p=0,3 được chọn vì có validation MAE nhỏ nhất ở pilot seed 42, song khoảng cách rất nhỏ. Kết quả test version 33/34 không được dùng để chọn p. Version 35 huấn luyện p=0,3 bằng ba seed, tối đa 30 epoch, early stopping 5 epoch, checkpoint chọn qua validation MAE. Các kết quả test của ứng viên này là đánh giá bổ sung, không phải tập test độc lập hoàn toàn với quá trình phát triển đồ án.

## Kiểm soát tính so sánh

Mọi cấu hình dùng Stage 1/2 hash, 7.974 sản phẩm đủ ảnh và văn bản, split thời gian, lịch sử 12 tuần, horizon 2 tuần, `log1p`, cùng định nghĩa metric. Mã kiểm tra các thuộc tính này trước khi gộp kết quả. Sản phẩm thiếu ảnh tự nhiên gồm 26 sản phẩm được báo riêng. Mặt nạ giả lập được gán cố định theo `article_id`, seed 2026; mỗi sản phẩm giữ cùng trạng thái thiếu qua các cửa sổ dự báo. Lịch sử được giữ lại 9, 6 hoặc 3 tuần gần nhất. Mốc sáu tuần phải khớp metric version 33.

Phần trăm suy giảm MAE được tính bằng `100 × (MAE_thiếu / MAE_đủ − 1)` trong cùng checkpoint và seed. Hiệu MAE ghép cặp bằng `MAE_ứng_viên − MAE_full_training`, nên giá trị âm là tốt hơn. Phép ghép dùng cùng `article_id`, tuần xuất phát và horizon. Bootstrap lấy mẫu lại theo sản phẩm, giữ toàn bộ cửa sổ/horizon của sản phẩm trong cùng cụm; khoảng tin cậy này không thay thế độ lệch chuẩn giữa ba seed. Kết quả có khoảng tin cậy bao gồm 0 hoặc đổi dấu giữa seed sẽ được diễn giải là chưa ổn định.

## Cách đọc kết quả

Chỉ báo hoàn thành khi `training/run_config.json`, `reanalysis/run_config.json`, `paired_comparison/run_config.json` và `final_manifest.json` đều có `status: complete`. Archive đầu ra `stage5-final-p03.zip` lưu bảng theo seed, bảng tỷ lệ thiếu, dự báo theo kịch bản, so sánh ghép cặp và biểu đồ. Nếu mô hình đa phương thức không vượt mô hình chỉ dùng doanh số, kết luận phải ghi rõ; hoàn thành Giai đoạn 5 nghĩa là đã đánh giá có kiểm soát, không có nghĩa giả thuyết đã được xác nhận.
