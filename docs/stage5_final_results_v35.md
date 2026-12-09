# Kết quả đánh giá Giai đoạn 5 — `DATN_Notebook` version 35

Nguồn chính: [notebook Kaggle riêng tư](https://www.kaggle.com/code/alexnguyen147/datn-notebook), archive `stage5-final-p03.zip` trong `results/stage5-v35/download/`; bản giải nén tại `results/stage5-v35/extracted/`. Kaggle báo `COMPLETE`; manifest huấn luyện, phân tích lại, so sánh ghép cặp và manifest cuối đều báo `complete`. Archive qua kiểm tra CRC, gồm 140 mục. Tất cả 216 dòng metric của các cấu hình version 33 được tính lại giống hệt version 34; cohort và thứ tự gán mask cùng hash. Dữ liệu test gồm 7.974 sản phẩm đủ ảnh và văn bản, 175.428 điểm dự báo mỗi seed/kịch bản. Metric ở đơn vị lượng bán gốc.

## Kết quả chính

`dropout_zero_p03` là ứng viên p=0,3 được chọn từ pilot validation version 34 (một seed, tối đa 8 epoch), sau đó huấn luyện với seed 42/43/44, tối đa 30 epoch, early stopping 5. Checkpoint được chọn bằng validation MAE. Ba mốc version 33 được giữ nguyên checkpoint. Dấu `±` biểu thị độ lệch chuẩn giữa ba seed.

| Cấu hình | Đủ dữ liệu: MAE | Mất ảnh: MAE | Mất text: MAE | Mất cả ảnh + text: MAE | Chỉ còn 6/12 tuần: MAE |
|:--|--:|--:|--:|--:|--:|
| Huấn luyện đủ modality | 0,9270 ± 0,0142 | 0,9448 ± 0,0365 | 0,9571 ± 0,0373 | 0,9917 ± 0,0454 | 0,9918 ± 0,0111 |
| Dropout + zero, p=0,2 | 0,9268 ± 0,0162 | 0,9268 ± 0,0065 | 0,9267 ± 0,0182 | 0,9288 ± 0,0066 | 0,9491 ± 0,0238 |
| Dropout + zero, p=0,3 | 0,9289 ± 0,0142 | 0,9344 ± 0,0085 | 0,9285 ± 0,0150 | 0,9347 ± 0,0082 | 0,9429 ± 0,0138 |
| Dropout + mask học được, p=0,2 | 0,9384 ± 0,0152 | 0,9489 ± 0,0213 | 0,9360 ± 0,0121 | 0,9506 ± 0,0203 | 0,9469 ± 0,0243 |

Khi mất đồng thời ảnh và văn bản, MAE tăng trung bình 6,96% so với đủ dữ liệu ở mô hình huấn luyện đầy đủ, 0,24% ở p=0,2 và 0,63% ở p=0,3. Hiệu MAE ghép cặp so với `full_training` là −0,0629 ± 0,0520 (p=0,2) và −0,0570 ± 0,0504 (p=0,3) giữa ba seed; số âm tốt hơn. Ở seed 43, khoảng tin cậy bootstrap theo sản phẩm của p=0,3 so với `full_training` khi thiếu cả hai là [−0,0263; 0,0199], vẫn bao gồm 0. Vì vậy bằng chứng nghiêng về giảm suy giảm trung bình, nhưng hiệu quả không đồng đều giữa các seed.

## p=0,3 so với p=0,2

So sánh lại trên cùng các điểm dự báo cho thấy p=0,3 **không thắng p=0,2 một cách ổn định**. Hiệu MAE trung bình `p03 − p02` là +0,0022 khi đủ modality, +0,0076 khi thiếu ảnh và +0,0059 khi thiếu cả ảnh lẫn text. Với lịch sử còn sáu tuần, p=0,3 tốt hơn trung bình 0,0063 MAE nhưng dấu của hiệu đổi giữa các seed. Với chỉ ba tuần lịch sử, hai cấu hình có MAE lần lượt 1,0731 (p=0,3) và 1,0914 (p=0,2), trong khi `full_training` là 1,1178; chênh lệch p=0,3 so với p=0,2 chịu ảnh hưởng lớn bởi seed 44. Do đó nên giữ p=0,2 làm cấu hình chính đã định trước và trình bày p=0,3 là ablation bổ sung.

## Đối chứng doanh số và giới hạn

Trên đúng 7.974 sản phẩm, MAE của `fusion_sales` là 0,9245 ± 0,0133 và `sales_transformer` là 0,9249 ± 0,0172 (version 34). Khi đủ modality, `fusion_full` là 0,9270 ± 0,0142, p=0,2 là 0,9268 ± 0,0162 và p=0,3 là 0,9289 ± 0,0142. Khi che cả ảnh và text, p=0,2 đạt 0,9288, vẫn không tốt hơn `fusion_sales`; đầu vào của đối chứng doanh số không thay đổi ở kịch bản này. Chưa có bằng chứng ảnh và text làm MAE tốt hơn đối chứng chỉ dùng doanh số. Việc giảm suy giảm khi đầu vào bị che không đồng nghĩa tăng độ chính xác tổng thể.

Nhóm ảnh thiếu tự nhiên chỉ có 26 sản phẩm, 572 điểm dự báo mỗi seed; nhu cầu trung bình 14,25, cao hơn nhiều so với tập đủ modality. MAE nhóm này là 5,0820 ± 0,3343 ở p=0,3 và 5,5894 ± 0,4555 ở p=0,2, nhưng cỡ mẫu và phân bố khác nên chỉ xem là quan sát bổ sung. Khoảng tin cậy bootstrap lấy mẫu lại theo sản phẩm trên checkpoint cố định; không phản ánh đầy đủ bất định huấn luyện. Version 35 vẫn dùng cùng tập test đã được xem ở các phiên trước, vì vậy các thử nghiệm mới là xác nhận bổ sung trong quá trình phát triển, không phải một test độc lập hoàn toàn.

## Kết luận để trình bày

Quy trình đánh giá Giai đoạn 5 đã hoàn thành: có nhiều seed, các kịch bản thiếu ảnh/text/cả hai/lịch sử, tỷ lệ thiếu 0–100%, đối chứng cùng cohort, phân tích ghép cặp, nhóm ảnh thiếu thật và đầy đủ manifest. Kết quả ủng hộ kết luận hẹp: modality dropout với zero vector làm mô hình fusion **ít suy giảm hơn chính kiến trúc đó khi huấn luyện chỉ với modality đầy đủ**. Kết quả chưa chứng minh mô hình đa phương thức tốt hơn mô hình chỉ dùng chuỗi bán hàng, và chưa chứng minh p=0,3 hay mask học được tốt hơn p=0,2.
