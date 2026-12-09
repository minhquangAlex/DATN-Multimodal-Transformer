# Kết quả follow-up Giai đoạn 5 — lịch sử Kaggle version 34

> Tài liệu này lưu kết quả follow-up version 34. Dùng [protocol cuối](stage5_final_protocol.md) và [kết quả version 35](stage5_final_results_v35.md) làm nguồn hiện hành.

**Cập nhật:** Lượt đánh giá cuối version 35 đã hoàn tất với ứng viên p=0,3 trên ba seed, thêm lịch sử còn 3/9 tuần và so sánh ghép cặp. Xem [kết quả version 35](stage5_final_results_v35.md) để dùng số mới nhất; phần dưới giữ lại nguồn và diễn giải version 34.

Nguồn: [notebook riêng tư](https://www.kaggle.com/code/alexnguyen147/datn-notebook), output `stage5-followup-v33.zip` của version 34; bản tải về tại `results/stage5-v34/download/`. `followup_manifest.json` và manifest phân tích báo `complete`; hai đối chứng chuỗi bán hàng báo `complete`; năm ablation báo `validation_complete`. Không xem kết quả validation ablation là metric test.

## Thiết kế đối chiếu

- Dùng lại chín checkpoint hoàn tất của version 33, ba cấu hình (`full_training`, `dropout_zero`, `dropout_learned`) × seed 42/43/44. Không huấn luyện lại chúng.
- Tập giả lập thiếu modality gồm 7.974 sản phẩm đủ ảnh và văn bản; cùng Stage 1/2 hash, split thời gian, lịch sử 12 tuần và horizon 2 tuần. Che cố định theo sản phẩm với seed 2026 ở mức 0%, 10%, 25%, 50%, 75%, 100%; 0% và 100% được đối chiếu với version 33. Sai khác lớn nhất của MAE/RMSE/wMAPE tại 100% dưới `7e-7`.
- Đánh giá riêng 26 sản phẩm thiếu ảnh thật. Hai đối chứng chỉ dùng chuỗi bán hàng được huấn luyện mới trên đúng 7.974 sản phẩm và ba seed, cùng `log1p`, split, horizon, checkpoint chọn bằng validation MAE.
- Năm ablation mới chỉ dùng seed 42 và validation, tối đa 8 epoch; cấu hình p=0,2 cho cả ba modality lấy từ pilot version 33.

## Kết quả test

Các số dưới đây là MAE trung bình ± độ lệch chuẩn giữa ba seed, trong đơn vị số lượng bán. Mức 100% nghĩa là toàn bộ sản phẩm trong tập đủ modality bị che nguồn tương ứng; trường hợp lịch sử chỉ giữ sáu tuần gần nhất.

| Tình huống | Huấn luyện đầy đủ | Dropout + zero | Dropout + mask học được |
|:--|--:|--:|--:|
| Đủ modality | 0,9270 ± 0,0142 | 0,9268 ± 0,0162 | 0,9384 ± 0,0152 |
| Mất toàn bộ ảnh | 0,9448 ± 0,0365 | 0,9268 ± 0,0065 | 0,9489 ± 0,0213 |
| Mất toàn bộ văn bản | 0,9571 ± 0,0373 | 0,9267 ± 0,0182 | 0,9360 ± 0,0121 |
| Mất cả ảnh và văn bản | 0,9917 ± 0,0454 | 0,9288 ± 0,0066 | 0,9506 ± 0,0203 |
| Chỉ còn 6/12 tuần lịch sử | 0,9918 ± 0,0111 | 0,9491 ± 0,0238 | 0,9469 ± 0,0243 |

Khi mất cả ảnh và văn bản, `dropout_zero` giảm MAE so với `full_training` ở cả ba seed: lần lượt 0,1039; 0,0044; 0,0803. Mô hình huấn luyện đầy đủ tăng MAE trung bình 6,96% so với chính nó khi đủ modality; `dropout_zero` tăng 0,24%. Đây là bằng chứng về **độ bền trước thiếu modality tương đối so với cùng kiến trúc không dropout**. Mask token học được chưa cải thiện nhất quán so với zero vector.

Đường cong 10–75% và dự báo theo kịch bản ở `results/stage5-v34/extracted/reanalysis/`. Phân tích theo horizon cho trường hợp mất cả ảnh và văn bản cho thấy MAE tuần thứ hai lớn hơn tuần thứ nhất ở cả ba cấu hình. Kết quả theo nhóm sản phẩm và độ thưa cũng được lưu, nhưng các nhóm nhỏ cần xem cùng `n_predictions`, không chỉ đọc MAE.

## Đối chứng chỉ dùng chuỗi bán hàng

| Mô hình trên cùng 7.974 sản phẩm | Test MAE (mean ± SD) | Test RMSE (mean ± SD) |
|:--|--:|--:|
| `fusion_full` version 33 | 0,9270 ± 0,0142 | 6,5222 ± 0,1697 |
| `fusion_sales` | 0,9245 ± 0,0133 | 6,6325 ± 0,1214 |
| `sales_transformer` | 0,9249 ± 0,0172 | 6,6574 ± 0,1604 |

Chênh lệch MAE rất nhỏ và không ổn định theo seed: `fusion_full` tốt hơn `fusion_sales` ở seed 42, kém hơn ở seed 43 và 44. Vì vậy hiện **chưa có bằng chứng ảnh và văn bản làm tăng độ chính xác dự báo khi đủ dữ liệu**; cũng chưa thể khẳng định mô hình chịu thiếu modality tốt hơn mô hình chỉ dùng doanh số. Đóng góp đã thấy là modality dropout giảm suy giảm khi đầu vào vốn được huấn luyện là đa phương thức bị thiếu. Cần cải thiện cơ chế dùng ảnh/văn bản rồi đánh giá độc lập trước khi tuyên bố hiệu quả tổng thể.

## Ảnh thiếu thật và ablation

Trên 26 sản phẩm thiếu ảnh thật (572 điểm dự báo), MAE trung bình lần lượt là 6,6596 (`full_training`), 5,5894 (`dropout_zero`) và 5,6542 (`dropout_learned`). Không so trực tiếp các MAE này với bảng 7.974 sản phẩm: nhu cầu thực tế trung bình trên 26 sản phẩm là 14,25 sản phẩm/điểm dự báo, so với 1,67 trên tập đủ modality; cỡ mẫu cũng rất nhỏ.

Validation MAE tốt nhất của các ablation seed 42 nằm trong khoảng 1,3913–1,4072. p=0,3 cho cả ba modality có MAE 1,3913, so với p=0,2 là 1,3958 và p=0,1 là 1,3961. Khoảng cách nhỏ trên một seed, nên không chọn p=0,3 làm cấu hình thắng cuộc hoặc sử dụng test version 33 để chọn xác suất. Chỉ nên xem đây là tín hiệu để thiết kế thí nghiệm kế tiếp.

## Việc cần làm trước khi kết luận đồ án

Ưu tiên chứng minh ảnh/văn bản có giá trị bổ sung so với lịch sử bán hàng: kiểm tra chất lượng embedding, chiến lược fusion và đối chứng theo nhóm sản phẩm có ảnh/text thực sự hữu ích. Sau đó khóa thiết kế bằng validation, chạy nhiều seed trên cùng cohort và mới đánh giá test độc lập. Chỉ bổ sung alignment/contrastive nếu ablation validation cho thấy lợi ích rõ; không chỉnh mô hình theo đường cong test version 34.
