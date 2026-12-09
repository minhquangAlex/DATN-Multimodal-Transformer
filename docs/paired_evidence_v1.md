# Phân tích ghép cặp từ dự báo Stage 4–5 đã lưu

Nguồn là archive gốc Stage 4 version 21 và `reanalysis` Stage 5 version 35. Mã `src/pipeline/evaluate_paired_evidence.py` so dự báo trên cùng `article_id`, `forecast_origin`, `horizon`; kiểm tra giá trị thực tế, cohort, hash dữ liệu và cấu hình trước khi tính. Dataset Kaggle riêng tư `alexnguyen147/hm-datn-stage5-v35-predictions` giữ nguyên dự báo version 35 để notebook có thể tự tính lại trên CPU. Kết quả local ở `results/paired-evidence-v1/` gồm 90 so sánh theo seed, bảng tóm tắt và hash của mọi tệp dự báo đã dùng.

Hiệu MAE dưới đây bằng **mô hình bên trái trừ mô hình bên phải**; số âm là bên trái tốt hơn. `± SD` là độ lệch chuẩn giữa ba seed 42/43/44. Mỗi hàng đều so trên cùng 7.974 sản phẩm và các mốc test lịch sử.

| So sánh | Kịch bản | Hiệu MAE trung bình ± SD | Seed tốt hơn |
|:--|:--|--:|--:|
| `fusion_full` − `fusion_sales` | Đủ đầu vào | +0,00249 ± 0,00585 | 1/3 |
| `fusion_sales_image` − `fusion_sales` | Đủ đầu vào | +0,00598 ± 0,01184 | 1/3 |
| `fusion_sales_text` − `fusion_sales` | Đủ đầu vào | +0,00632 ± 0,00900 | 0/3 |
| Dropout zero p=0,2 − không dropout | Thiếu cả ảnh và text | −0,06285 ± 0,05196 | 3/3 |
| Dropout zero p=0,3 − p=0,2 | Thiếu cả ảnh và text | +0,00586 ± 0,00824 | 0/3 |
| Mask học được p=0,2 − zero p=0,2 | Thiếu cả ảnh và text | +0,02177 ± 0,02552 | 1/3 |
| Dropout zero p=0,2 − `fusion_sales` | Thiếu cả ảnh và text | +0,00434 ± 0,01982 | 2/3 |

Khoảng tin cậy 95% trong `paired_seed_results.csv` được tính **riêng từng seed** bằng lấy mẫu lại sản phẩm và các khối hai mốc dự báo liên tiếp. Độ lệch chuẩn theo seed được báo riêng; không coi 175.428 điểm dự báo của mỗi seed là các quan sát độc lập. Đây là phân tích **khám phá trên tập test đã xem nhiều lần**; khoảng tin cậy không khôi phục tính độc lập của test.

## Điều kiện cho một phép kiểm chứng mới

Muốn khẳng định ảnh/text hoặc p=0,3/mask học được cải thiện một cách ổn định, cần khóa cấu hình, metric chính và tiêu chí kết luận trước khi dùng dữ liệu thời gian mới hoặc một bộ dữ liệu khác. Các fold rolling-origin trên 104 tuần cũ chỉ là backtest hồi cứu. Nếu tạo fold sớm hơn, phải chọn lại sản phẩm bằng riêng giai đoạn train của fold và tái tạo embedding cho cohort tương ứng; tập 8.000 sản phẩm hiện tại được chọn theo mốc train của thí nghiệm cũ. Không dùng lại test 2020-W27–W38 để chọn tiếp cấu hình rồi gọi đó là xác nhận độc lập.
