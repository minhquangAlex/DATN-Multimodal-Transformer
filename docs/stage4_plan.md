# Kế hoạch Giai đoạn 4 — Transformer đa phương thức khi đủ dữ liệu

**Trạng thái kiểm toán hiện tại:** archive gốc version 21 đã được khôi phục: 18 hàng test (sáu cấu hình × ba seed), manifest, lịch sử học, dự báo và checkpoint. Độ nhạy `fusion_full` ba seed dùng recovery manifest của version 25–26; run sales-only version 34 có manifest `complete` trên cùng cohort. Các hash mã nguồn trong run version 21 được lưu, nhưng một số tệp mã hiện tại đã thay đổi sau run nên cần phiên bản mã lịch sử để tái lập quá trình huấn luyện chính xác. Xem [kết quả và giới hạn](stage4_description.md).

## 1. Câu hỏi và ranh giới

**Câu hỏi chính:** Với cùng lịch sử bán hàng, tập sản phẩm, phép chia thời gian và ngân sách huấn luyện, Transformer hợp nhất token lịch sử–ảnh–văn bản có cải thiện dự báo hai tuần so với Transformer chỉ dùng lịch sử và MLP đa phương thức không?

Biến đích là **số giao dịch quan sát theo sản phẩm–tuần**, đại diện thực nghiệm cho lượng bán; dữ liệu không có tồn kho để xác định toàn bộ nhu cầu tiềm ẩn. Giai đoạn này chỉ đánh giá kiến trúc **khi đủ ba nguồn**. Học với modality dropout, mask token cho nguồn vắng mặt, thiếu một phần lịch sử và contrastive alignment là câu hỏi của Giai đoạn 5. Không dùng biểu đồ attention để suy ra đóng góp nhân quả của một nguồn.

## 2. Dữ liệu và phép so sánh cố định

| Thành phần | Quy định |
| --- | --- |
| Nguồn | Stage 1 v2 (`processed_data/v2`) và embedding v2 (`embeddings/v2`); xác minh hash, thứ tự `article_id`, metadata và vector hữu hạn trước khi chạy. |
| Tập chính | Giao của danh sách 8.000 sản phẩm đã chọn với các sản phẩm có **ảnh và văn bản thật, đọc được**. Audit hiện ghi 7.974 ảnh khả dụng và 8.000 văn bản; số mẫu thực tế phải xác nhận lại từ metadata khi chạy. Không thay ảnh thiếu bằng ảnh đen rồi gọi là full modality. |
| Thời gian | Giữ 104 tuần và split 80 train / 12 validation / 12 test của Stage 3; cùng rolling origin và quy tắc hai target nằm trọn trong split. |
| Cửa sổ | 12 tuần lịch sử (`L=12`) → hai tuần tương lai (`H=2`); không đổi horizon trong bảng chính. |
| Đầu vào | `log1p` cho lịch sử; embedding ảnh CLIP 768 chiều và text MiniLM 384 chiều đã L2-normalize trong artifact. Không fit chuẩn hóa mới trên validation/test. |
| Đầu ra | Hai dự báo trong không gian `log1p`; `expm1`, chặn âm về 0 trước khi tính metric, đúng quy tắc Stage 3. |
| Chọn mô hình | Chỉ dùng validation MAE để chọn checkpoint và siêu tham số. Test chỉ đánh giá sau khi chốt cấu hình. |

Lọc 26 sản phẩm thiếu ảnh làm thay đổi tập đánh giá. Vì vậy **không lấy MAE Stage 3 trên 8.000 sản phẩm làm đối chứng trực tiếp**. Cần chạy lại các đối chứng dưới đây trên đúng tập sản phẩm Stage 4, cùng split và cùng seed. Số mẫu dự kiến nếu đúng 7.974 sản phẩm là 534.258 train và 87.714 cho mỗi tập validation/test; các số này là phép tính từ số origin hiện hành (67/11/11), phải xác nhận bằng DataModule.

## 3. Kiến trúc chính: token-level fusion

1. **12 token lịch sử:** mỗi giá trị bán của một tuần được chiếu từ 1 chiều sang `d_model=64`. Cộng positional encoding theo thứ tự tuần và type embedding `sales`.
2. **Token ảnh:** chiếu embedding 768 → 64 bằng linear layer, cộng type embedding `image`.
3. **Token văn bản:** chiếu embedding 384 → 64 bằng linear layer, cộng type embedding `text`.
4. **Hợp nhất:** ghép `[CLS]`, 12 token lịch sử, token ảnh và token văn bản; dùng Transformer Encoder hai layer, bốn attention head, feed-forward 128, dropout 0,1. Chỉ positional encoding cho chuỗi tuần; không gán vị trí thời gian giả cho ảnh/văn bản.
5. **Dự báo:** lấy đầu ra `[CLS]`, qua head 64 → 32 → 2. Kiểm tra đầu ra có dạng `(batch, 2)` và loss/backprop hữu hạn.

Thông số trên là **cấu hình khởi đầu**, không phải kết quả tối ưu. Cần lưu số tham số của mô hình và thời gian/epoch. Không mở rộng tìm kiếm nhiều kiến trúc trên test. Nếu cấu hình khởi đầu bất ổn, thử tối đa một điều chỉnh đã định trước (learning rate `1e-3` → `3e-4`) theo validation, ghi cả hai cấu hình và lý do chọn.

## 4. Ma trận thí nghiệm tối thiểu

| Mã | Mô hình / đầu vào | Mục đích |
| --- | --- | --- |
| A | Transformer chuỗi thời gian của Stage 3; chỉ lịch sử | Mốc self-attention theo thời gian trên cùng 7.974 sản phẩm. |
| B | Multimodal MLP của Stage 3; lịch sử + ảnh + văn bản | Mốc fusion đơn giản trên cùng 7.974 sản phẩm. |
| C | Kiến trúc Transformer mới; chỉ lịch sử | Tách tác động của kiến trúc mới khỏi tác động thêm modality. |
| D | Transformer mới; lịch sử + ảnh | Đo giá trị ảnh trong cùng kiến trúc. |
| E | Transformer mới; lịch sử + văn bản | Đo giá trị văn bản trong cùng kiến trúc. |
| F | Transformer mới; lịch sử + ảnh + văn bản | Mô hình Giai đoạn 4, so với A–E. |

Ở C–F, token không thuộc cấu hình được **loại khỏi chuỗi token ngay từ train**; không giả lập thiếu dữ liệu đột ngột. Từng cấu hình được huấn luyện từ đầu. Dùng ba seed `42, 43, 44`, tối đa 30 epoch, early stopping patience 5, batch 256, Adam, log-MSE và gradient clip norm 1,0 như Stage 3. Như vậy tối đa **18 lần huấn luyện** (6 cấu hình × 3 seed); đây là khối lượng cấu hình, không phải thời gian chạy dự báo. Có thể tái sử dụng checkpoint A/B chỉ nếu chứng minh chúng được huấn luyện trên đúng tập 7.974 sản phẩm và cùng protocol.

Thứ tự thực thi: A, B và C → F → D/E. Nếu F không chạy ổn định, sửa lỗi trước khi thực hiện D/E. Nếu F không vượt A/B, vẫn chạy D/E để hiểu liệu nguồn ảnh hoặc văn bản có giúp trong kiến trúc này không. Mọi kết quả đều được báo cáo, không chỉ cấu hình thắng.

## 5. Các cổng kiểm tra trước khi train lớn

| Cổng | Cách kiểm tra | Điều kiện qua cổng |
| --- | --- | --- |
| Dữ liệu | Nạp Stage 1 + embedding bằng validator hiện có; đối chiếu ID/hash/availability; in số sản phẩm và origin sau lọc. | Không lệch metadata, không NaN/Inf, không ảnh thiếu trong tập chính, các target không vượt split. |
| Tensor | Batch thật đi qua từng cấu hình C–F, forward/backward một bước. | Shape `(B, 2)`, gradient hữu hạn, không thay đổi target hay thứ tự mẫu. |
| Overfit nhỏ | Học một tập mẫu train nhỏ cố định và đánh giá lại chính tập đó. | Loss giảm rõ ràng; nếu không, kiểm tra projection, CLS, target transform và optimizer. Đây chỉ là kiểm thử, không phải kết quả báo cáo. |
| Kaggle smoke run | Một seed, tối đa hai epoch, bật GPU, lưu run thử riêng. | Xác nhận device CUDA thực tế, tốc độ/epoch, bộ nhớ, checkpoint và CSV xuất đúng; không dùng test để chọn cấu hình. |
| Run chính | Sau smoke run, chạy đủ ba seed với validation đầy đủ. | `run_config.json` có `status: complete`; đủ metric, checkpoint và dự báo cho mọi cấu hình. |

Ước lượng thời gian từ smoke run trên đúng GPU và batch thật; không cam kết thời lượng trước khi đo. Nếu quá chậm, ưu tiên giảm độ phức tạp mô hình hoặc tối ưu nạp dữ liệu trên **cùng tập và split**, không cắt validation/test của run chính.

## 6. Đánh giá và quy tắc kết luận

Đánh giá MAE, RMSE, wMAPE (%) và sMAPE (%) trên lượng bán gốc; báo cáo mean ± độ lệch chuẩn qua ba seed. Bảng chính gồm A–F trên cùng tập test. Lưu thêm kết quả từng seed, từng horizon `h=1/2`, nhóm sản phẩm và nhóm độ thưa được xác định bằng train. Với wMAPE của nhóm có tổng actual bằng 0, ghi `NA` thay vì 0.

Quy tắc đọc kết quả:

- **F so với A:** lợi ích tổng hợp của kiến trúc và thông tin bổ sung so với Transformer chuỗi cũ.
- **F so với B:** kiến trúc Transformer mới có hơn fusion MLP hay không.
- **F so với C, D, E:** giá trị thêm từng nguồn trong *cùng họ kiến trúc*; đọc cả độ lệch chuẩn, không kết luận chỉ từ chênh lệch một seed.
- Nếu MAE cải thiện nhưng RMSE xấu đi, báo cáo cả hai và phân tích sai số lớn. Không tuyên bố mô hình tốt nhất trên mọi tiêu chí.
- Không gọi kết quả Stage 4 là khả năng chịu thiếu modality; câu hỏi đó cần Stage 5 trên cùng checkpoint và các đối chứng huấn luyện có mask.

## 7. File dự kiến và đầu ra giao nộp

| Vị trí | Nội dung dự kiến |
| --- | --- |
| `src/models/multimodal_transformer.py` | Token projections, type/position embedding, Transformer fusion và forecast head. |
| `src/data/dataset.py` | Tùy chọn lọc tập đủ modality **trước khi** tạo DataLoader; giữ validator/hash và split hiện có. |
| `src/pipeline/train_stage4.py` | Runner riêng cho A–F, seed, cấu hình, checkpoint và metric. Tái sử dụng `BaseTrainer`/metric hiện có nếu phù hợp; tránh thay đổi kết quả Stage 3. |
| `notebooks/04_multimodal_transformer.ipynb` | Cell cấu hình đường dẫn Kaggle, preflight, smoke run, run chính và đóng gói kết quả. |
| `tests/` | Kiểm thử có ý nghĩa cho token/shape, lọc đúng ID, split, và một bước huấn luyện. Không chạy 18 train trong test tự động. |
| `results/stage4/<run_id>/` | `run_config.json`, metric từng seed/tổng hợp, metric chi tiết, dự báo theo mẫu, checkpoint và log lịch sử. |
| `docs/stage4_description.md` | Chỉ viết kết quả và hình sau khi run hoàn tất; gắn run ID và nguồn CSV cho từng số liệu. |

**Hoàn thành Giai đoạn 4** khi mô hình F và các đối chứng A–E đều có run hoàn tất trên cùng tập/split qua ba seed, bảng và hình có thể tạo lại từ CSV, cùng một kết luận rõ về lợi ích hoặc giới hạn của fusion Transformer. Khi đó mới dùng checkpoint F làm điểm xuất phát cho Giai đoạn 5.

## 8. Nguồn hiện trạng dùng để lập kế hoạch

- `results/v2/20260920T085601Z_2c55ebb8/run_config.json` và `seed_summary.csv`: run Stage 3 đã hoàn tất, ba seed, cấu hình train, độ phủ embedding.
- `src/data/dataset.py`: dataset, cờ khả dụng embedding và cửa sổ không vượt split.
- `src/utils/trainer.py`: `log1p`, chọn checkpoint theo validation MAE, inverse transform và metric.
- `src/models/sales_transformer.py`, `src/models/baselines.py`: hai mốc kiến trúc đang có.
