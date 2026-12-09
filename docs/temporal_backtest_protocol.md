# Backtest hồi cứu theo ba mốc thời gian

Mục tiêu là kiểm tra kết quả của bốn cấu hình đầu vào và các chiến lược chịu thiếu modality qua nhiều giai đoạn lịch sử. Đây là **backtest hồi cứu** trên H&M 2018–2020, không phải test độc lập mới: kết quả test gốc 2020-W27–W38 đã được xem trong quá trình phát triển.

## Dữ liệu và chọn mẫu

`src/pipeline/prepare_temporal_backtest.py` tạo lại ba fold từ `weekly_sales_all.csv` và `articles.csv`. Mỗi fold chỉ đếm giao dịch trong phần train của chính nó, giữ điều kiện ≥20 tuần có bán và ≥50 giao dịch, rồi lấy mẫu phân tầng theo `product_group_name` với seed 42. Mỗi fold có 8.000 sản phẩm, 12 tuần validation, 12 tuần test, lịch sử L=12 và dự báo H=2. Quy tắc này loại bỏ việc dùng danh sách sản phẩm được chọn bằng các tuần tương lai của fold.

| Fold | Train đến | Validation | Test | Sản phẩm trùng bộ embedding cũ |
|:--|:--|:--|:--|--:|
| `fold_2019w52` | 2019-12-29 | 2020-W01–W12 | 2020-W13–W24 | 1.885/8.000 |
| `fold_2020w06` | 2020-02-09 | 2020-W07–W18 | 2020-W19–W30 | 2.063/8.000 |
| `fold_2020w14` | 2020-04-05 | 2020-W15–W26 | 2020-W27–W38 | 8.000/8.000 |

Hợp ba fold có 18.449 sản phẩm; 10.449 sản phẩm không thuộc bộ embedding 8.000 sản phẩm cũ. Do đó lượt chính phải trích xuất **toàn bộ union** bằng cùng một revision CLIP/MiniLM được ghim, rồi tạo bundle con có metadata/hash riêng cho từng fold qua `src/features/subset_embeddings.py`. Không trộn vector mới và vector cũ khi revision encoder ảnh cũ chưa được ghi đầy đủ.

Đã kiểm tra bằng `HMDataModule.setup()` với L=12, H=2: ba fold lần lượt có 53, 59 và 67 mốc dự báo train (424.000, 472.000 và 536.000 mẫu trước khi lọc ảnh/text khả dụng). Mỗi fold có 11 mốc validation và 11 mốc test, tương ứng 88.000 mẫu mỗi tập trước khi lọc. Cả hai tuần đích của mỗi cửa sổ nằm trong đúng split; số mẫu huấn luyện thực tế sẽ giảm nếu có sản phẩm thiếu ảnh/text.

## Các lượt chạy

1. **Preflight CPU:** kiểm hash archive, chọn mẫu train-only, tuần split và số lượng sản phẩm. Notebook hiển thị bảng này khi mọi cờ GPU tắt.
2. **Pilot GPU trên fold đầu:** `src/pipeline/run_temporal_backtest.py` trích xuất embedding cho đúng 8.000 sản phẩm của fold đầu, sau đó chạy `fusion_sales` và `fusion_full` trên train/validation, seed 42, tối đa 3 epoch. Pilot không đọc test; số liệu chỉ dùng để kiểm tra pipeline và thời gian.
3. **Lượt nhiều fold:** sau khi có union embedding cùng revision, mỗi Save Version chỉ chạy một task trên một fold. Task `modalities` gồm `fusion_sales`, `fusion_sales_image`, `fusion_sales_text`, `fusion_full`. Ba task còn lại là dropout zero p=0,2, dropout zero p=0,3 và mask học được p=0,2. Các task có năm seed 42–46, L=12, H=2, `log1p`, tối đa 30 epoch, early stopping 5 theo validation MAE. Lưu `run_config.json`, dự báo theo mẫu, lịch sử và checkpoint. Lượt này tốn GPU; chỉ dùng khi pilot và union embedding đã được kiểm tra.

## Tiêu chí kết luận

Pilot version 50 của `DATN_Notebook` đã chạy xong trên `fold_2019w52`, seed 42, tối đa ba epoch. Notebook tải về có SHA256 `a847a20bf03df9f9e109815c0a3f3b874a8547657ae943fb3bb0027235e106cf`; cell `temporal-backtest-preflight` (execution 39) in đủ sáu epoch và dòng `Pilot validation hoàn tất`. Bản khôi phục từ output notebook nằm ở `results/temporal-backtest/v50_notebook_recovered/`, gồm lịch sử epoch, bảng validation và manifest nguồn. Đây là các giá trị **được làm tròn tới năm chữ số thập phân trong log**, không phải file `validation_results.csv` gốc.

| Mô hình | Seed | Epoch tốt nhất | MAE validation |
|:--|--:|--:|--:|
| `fusion_sales` | 42 | 2 | 1,63307 |
| `fusion_full` | 42 | 2 | 1,65665 |

`fusion_full` cao hơn `fusion_sales` 0,02358 MAE (khoảng 1,44%) trong pilot này; MAE thấp hơn là tốt hơn. Pilot chỉ dùng một seed và validation, nên chưa chứng minh ưu thế ổn định hay chất lượng trên test. ZIP `stage3-archived-tables.zip` được tải từ Output chỉ là run Stage 3 cũ `20260920T085601Z_2c55ebb8`, không chứa bảng pilot hoặc checkpoint của fold.

MAE trên lượng bán gốc là metric chính; RMSE và wMAPE là phụ. So sánh dự báo ghép cặp theo sản phẩm, tuần xuất phát, horizon; báo mean ± SD theo seed, chênh lệch MAE và khoảng tin cậy có xét phụ thuộc theo sản phẩm/thời gian. Kịch bản thiếu modality dùng cùng checkpoint đã chọn trên validation. Nếu ưu thế đổi dấu giữa fold hoặc seed, hoặc có chi phí về MAE khi đủ modality, báo kết quả đó thay vì gọi cấu hình thắng ổn định. Không dùng test của fold để chọn p/kiến trúc.

Khi cần tuyên bố khái quát mạnh hơn, phải đánh giá cấu hình đã khóa trên dữ liệu thời gian sau 2020 hoặc một nguồn bán lẻ khác. Không gọi bất kỳ fold nào trong tài liệu này là holdout độc lập cuối cùng.
