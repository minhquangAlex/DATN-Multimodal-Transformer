# Cohort cold-start và baseline (bước 1)

Cohort warm-start của các Giai đoạn 3–5 gồm sản phẩm đã có ≥ 20 tuần bán, nên chuỗi bán gần nhất đã đủ thông tin và ảnh/văn bản chưa cho thấy lợi ích. Tài liệu này mô tả cohort cold-start dùng để kiểm tra khi nào các nguồn tĩnh có thể có ích, và kết quả baseline trên CPU. Chưa dùng embedding ảnh/văn bản.

Mã: `src/data/cold_start.py`, `src/pipeline/run_cold_start_baselines.py`; test: `tests/test_cold_start.py`.

## Định nghĩa

- **Ngày ra mắt:** tuần hoàn chỉnh đầu tiên có bán. Sản phẩm có ngày ra mắt trước tuần thứ 13 của dữ liệu bị loại (có thể đã bán từ trước khi dữ liệu bắt đầu). Dữ liệu không có ngày ra mắt thật, nên sản phẩm chỉ quan sát được từ lần bán đầu tiên.
- **Chia theo sản phẩm:** train/validation/test gồm sản phẩm có ngày ra mắt trong giai đoạn tương ứng (cùng mốc `2020-04-05` và `2020-06-28`). Mọi tuần đích nằm cùng tập với tuần ra mắt. Không sản phẩm nào xuất hiện ở hai tập.
- **Mẫu:** với tuổi $a \in \{1,2,3,4,6,8,12\}$ tuần, origin = ngày ra mắt + $a$; lịch sử gồm $a$ tuần đã quan sát (tuần ra mắt thuộc lịch sử, không thuộc đích vì luôn dương theo định nghĩa), đích là hai tuần kế. Tuần trước ra mắt là "chưa quan sát" (đặt 0 và có cờ), khác với "quan sát được và bán bằng 0".
- **Không lọc theo doanh số tương lai.** Mẫu embedding sau này (`in_embedding_sample`) chỉ dùng ngày ra mắt và nhóm hàng, seed 42.
- Tuổi 12 chỉ có ở train: validation và test chỉ kéo dài 12 tuần nên không đủ chỗ cho 12 tuần lịch sử cộng hai tuần đích.
- Metadata (loại, nhóm, màu, department, section…) được mã hóa chỉ bằng sản phẩm train; mức hiếm hoặc chưa từng thấy mã 0.
- Lượng bán là số dòng giao dịch quan sát được, không phải nhu cầu tiềm ẩn.

## Cohort

| Tập | Sản phẩm ra mắt | Mẫu | Tỷ lệ đích bằng 0 | Phần lượng bán của giai đoạn do sản phẩm ra mắt tạo ra |
|:--|--:|--:|--:|--:|
| train | 47.398 | 300.049 | 26,6% | 56,3% |
| validation | 6.788 | 25.876 | 30,1% | 25,8% |
| test | 8.687 | 26.598 | 22,3% | 27,9% |

Cohort warm-start 8.000 sản phẩm chỉ chiếm khoảng 4,8% lượng bán giai đoạn test, trong khi sản phẩm ra mắt trong giai đoạn đó chiếm khoảng 28%. (Con số 8.866 sản phẩm mới ở test trong một ước lượng nhanh trước đó có lẫn tuần cuối chưa hoàn chỉnh; số chính thức là 8.687.)

## Baseline trên validation (test chưa đọc)

`--evaluate-test` mặc định tắt; `run_config.json` ghi `test_evaluated: false`. Thang lượt bán rất lệch (trung bình 20,4 lượt/tuần), nên ngoài MAE còn báo MAE trên thang `log1p` (cùng thang với hàm mất mát huấn luyện).

| Baseline | MAE | MAE log1p | RMSE | Bias |
|:--|--:|--:|--:|--:|
| zero | 20,44 | 1,734 | 53,35 | −20,44 |
| last value | 15,85 | 0,679 | 45,85 | +1,62 |
| observed mean | 17,99 | 0,803 | 46,45 | +4,20 |
| age ratio (trung vị) | 16,89 | 0,763 | 46,83 | +1,30 |
| group median (theo loại sản phẩm) | 19,06 | 1,228 | 50,00 | −13,99 |
| GBM lịch sử | 13,23 | 0,671 | 36,85 | −2,27 |
| GBM metadata (không lịch sử) | 15,69 | 0,793 | 43,87 | −8,29 |
| GBM lịch sử + metadata | **12,43** | **0,618** | **35,12** | −2,08 |

MAE log1p theo tuổi sản phẩm:

| Tuổi (tuần) | 1 | 2 | 3 | 4 | 6 | 8 |
|:--|--:|--:|--:|--:|--:|--:|
| last value | 0,938 | 0,749 | 0,633 | 0,525 | 0,509 | 0,517 |
| GBM lịch sử | 0,963 | 0,752 | 0,584 | 0,516 | 0,501 | 0,487 |
| GBM metadata | 0,870 | 0,840 | 0,764 | 0,729 | 0,749 | 0,745 |
| GBM lịch sử + metadata | **0,796** | **0,701** | **0,573** | **0,500** | **0,493** | **0,488** |

## Nhận xét

- Khi chỉ có lịch sử rất ngắn, thông tin tĩnh có ích: ở tuổi 1 tuần, thêm metadata giảm MAE log1p của GBM từ 0,963 xuống 0,796 (−17%), ở tuổi 2 tuần −7%, từ tuổi 4 trở đi gần như không còn khác biệt. Metadata một mình (không lịch sử) đã tốt hơn last value ở tuổi 1 (0,870 so với 0,938).
- Đây là phạm vi mà ảnh và văn bản có thể đóng góp thêm; chưa kiểm chứng. Cần so với **metadata** chứ không chỉ so với chuỗi bán, vì ảnh/văn bản có thể trùng với thông tin màu, loại, nhóm.
- Sai số tuyệt đối bị chi phối bởi sản phẩm bán nhiều (RMSE ≈ 35–53). Nên dùng thêm MAE log1p và phân tầng theo doanh số tuần ra mắt (`baseline_results_by_launch_volume.csv`).
- Khác biệt giữa các baseline chỉ là một lần chạy GBM (seed 42, không tinh chỉnh); chưa có khoảng bất định.

## Chạy trên Kaggle

Notebook `DATN_Notebook` **version 51** (CPU, Python 3.12.13) chạy mục "Cohort cold-start và baseline", dựng bảng tuần từ giao dịch gốc của cuộc thi và nạp mã từ dataset private `alexnguyen147/hm-datn-coldstart-source-v1` (SHA-256 `cold_start.py` `ec1a961d…`, `run_cold_start_baselines.py` `79e84b64…`). Không có lỗi trong log. Output tải về `results/kaggle-downloads/v51-coldstart/`.

So với lần chạy cục bộ (Python 3.13): danh sách 62.873 sản phẩm ra mắt và `cold_start_summary.json` **giống hệt**; số mẫu bằng nhau ở mọi dòng; mọi chỉ số chênh nhiều nhất khoảng 3·10⁻⁵ (MAE) và 2·10⁻⁴ (wMAPE %), do khác phiên bản thư viện. Bảng tuần có nội dung giống hệt; hash SHA-256 của `weekly_sales_all.csv` và `week_calendar.csv` khác chỉ vì kiểu xuống dòng (CRLF cục bộ) và sai số số thực 10⁻¹⁶ ở `week_sin/cos`; `articles.csv` trùng hash. `run_config.json` ghi `status: complete`, `test_evaluated: false`, chỉ có split `val` trong bảng kết quả.

## Độ phủ ảnh và văn bản (Kaggle version 52, CPU)

`src/features/audit_cold_start_inputs.py` kiểm tra sự tồn tại của file ảnh cho mọi sản phẩm ra mắt và giải mã ảnh của mẫu sẽ trích embedding (`in_embedding_sample`); chưa trích embedding nào. Thư mục ảnh có 105.100 file. Output tải về `results/kaggle-downloads/v52-audit/results/cold_start_v1_audit/`; log không có lỗi, bước kiểm tra mất khoảng 15 phút trên CPU.

| Tập | Sản phẩm ra mắt | Có file ảnh | Mẫu embedding | Giải mã được | Văn bản khác nhau (hiện tại) | Văn bản khác nhau (thêm màu, department, section, garment group) |
|:--|--:|--:|--:|--:|--:|--:|
| train | 47.398 | 99,91% | 8.001 | 99,95% | 6.682 | 7.834 |
| validation | 6.788 | 99,87% | 6.788 | 99,87% | 4.135 | 6.519 |
| test | 8.687 | 99,92% | 7.999 | 99,91% | 4.939 | 7.705 |
| tất cả | 62.873 | 99,91% | 22.788 | 99,91% | 14.323 | 21.704 |

- Thiếu ảnh chỉ 58 sản phẩm trên 62.873 (7 ở test, 9 ở validation, 4 trong mẫu train), không file nào hỏng (không có trạng thái `unreadable`). Không nhóm hàng nào có tỷ lệ có ảnh dưới 99,7% (nhóm ≥ 50 sản phẩm). Số này quá nhỏ để dùng làm thí nghiệm thiếu ảnh tự nhiên; thiếu modality vẫn phải mô phỏng.
- Mọi sản phẩm đều có văn bản. Tuy nhiên với công thức văn bản hiện tại (tên, loại, nhóm, mô tả), mẫu 22.788 sản phẩm chỉ có 14.323 văn bản khác nhau (62,9%), tức nhiều sản phẩm chia sẻ cùng một vector text. Thêm màu, department, section và garment group nâng lên 21.704 (95,2%). Nên dùng bản văn bản bổ sung khi trích embedding cho cohort này.
- Chưa kiểm tra trùng ảnh (ở Stage 2: 7.972 vector ảnh khác nhau trên 7.974 ảnh đọc được).

## Embedding và baseline dùng embedding (Kaggle version 53, GPU)

`src/features/extract_cold_start_embeddings.py` trích CLIP ViT-B/32 và MiniLM cho mẫu 22.788 sản phẩm (train 8.001, validation 6.788, test 7.999) bằng bộ trích và kiểm định của Giai đoạn 2. Văn bản là văn bản Giai đoạn 2 bổ sung màu, department, section và garment group. Revision đã ghim: CLIP `3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268`, MiniLM `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`; `transformers 5.0.0`, `sentence-transformers 5.4.1`, thiết bị `cuda`; kiểm định `passed`. Có 22.768 ảnh khả dụng (20 thiếu, placeholder 0 kèm cờ), 22.738 vector ảnh và 21.819 vector văn bản khác nhau (95,7%). Kiểm tra ngữ nghĩa: láng giềng gần nhất theo embedding cùng nhóm hàng ở 84,3% (ảnh) và 95,9% (văn bản), so với 19,7% khi embedding ngẫu nhiên.

`src/pipeline/run_cold_start_embedding_baselines.py` so sánh trên **cùng tập huấn luyện** (sản phẩm train trong mẫu, 50.473 mẫu), đánh giá trên validation (25.876 mẫu, test không đọc). PCA 16 chiều cho mỗi loại fit chỉ trên train; đối chứng hoán vị gán embedding của sản phẩm khác trong cùng tập (3 hạt giống). MAE log1p, tất cả tuổi:

| Nhóm | Phương pháp | MAE log1p | MAE |
|:--|:--|--:|--:|
| Chỉ thông tin tĩnh (không lịch sử) | trung vị theo loại sản phẩm | 1,242 | 19,21 |
| | k-NN ảnh / văn bản / cả hai | 1,072 / 0,978 / **0,962** | 18,28 / 17,63 / 17,52 |
| | GBM metadata (`m`) | 0,818 | 16,08 |
| | GBM metadata + PCA ảnh và văn bản (`m_both`) | **0,808** | 15,86 |
| | `m_both` với embedding hoán vị (3 lần) | 0,815 – 0,819 | – |
| Có lịch sử | last value | 0,679 | 15,85 |
| | GBM lịch sử (`h`) | 0,674 | 13,21 |
| | GBM lịch sử + metadata (`hm`) | 0,628 | 12,48 |
| | `hm` + PCA ảnh / văn bản / cả hai | 0,626 / 0,627 / 0,627 | 12,46 / 12,50 / 12,49 |
| | `hm` + cả hai, embedding hoán vị (3 lần) | 0,627 – 0,628 | – |

Hiệu MAE log1p ghép cặp (âm: phương pháp đầu tốt hơn; CI 95% bootstrap theo sản phẩm trên validation):

| So sánh | Tất cả tuổi | Tuổi 1 | Tuổi 2 |
|:--|:--|:--|:--|
| `m_both` − `m` | −0,0103 [−0,0146; −0,0065] | −0,0089 | −0,0091 |
| `m_both` − `m_both` hoán vị (3 lần) | −0,0071 đến −0,0104 (CI đều loại trừ 0) | −0,0057 đến −0,0101 | −0,0069 đến −0,0113 |
| `hm_both` − `hm` | −0,0008 [−0,0017; 0,0000] | +0,0003 [−0,0015; 0,0019] | −0,0012 [−0,0026; 0,0002] |
| `hm_both` − `hm_both` hoán vị (3 lần) | −0,0005 đến −0,0012 (hai trong ba CI chứa 0) | −0,0016 đến +0,0010 (đều chứa 0) | −0,0019 đến +0,0006 |

### Nhận xét

- **Khi đã có lịch sử và metadata, ảnh và văn bản không thêm thông tin phát hiện được.** Hiệu `hm_both − hm` là −0,0008 (≈ 0,1%), nằm trong dải của đối chứng hoán vị (0,6273–0,6280) và ở tuổi 1 bằng +0,0003. Phần lớn giá trị của thông tin tĩnh ở tuần đầu đã nằm trong metadata (tuổi 1: 0,965 → 0,795), không phải trong embedding.
- **Khi chỉ có thông tin tĩnh, embedding có thêm một chút:** `m_both` tốt hơn `m` khoảng 1,3% (MAE log1p 0,808 so với 0,818), và tốt hơn cả ba lần hoán vị (0,815–0,819), nên không phải hiệu ứng của nhiễu. Đây là tín hiệu nhỏ nhưng thật.
- **k-NN theo embedding vượt xa trung vị theo loại sản phẩm (0,962 so với 1,242) nhưng kém GBM dùng metadata (0,818).** Embedding có giá trị khi **không có** metadata; với danh mục đã có metadata thì giá trị biên nhỏ.
- **Văn bản bổ sung chứa chính các trường metadata** (màu, department, section, garment group) nên trùng thông tin với metadata theo cách xây dựng; điều này góp phần làm tín hiệu biên của văn bản nhỏ.
- **Mức nhiễu:** chạy với embedding ngẫu nhiên cho `m_both − m` = −0,0065 với CI loại trừ 0. CI bootstrap theo sản phẩm chỉ phản ánh độ bất định của tập validation, không phản ánh dao động khi huấn luyện lại, nên kết luận phải dựa trên so sánh với hoán vị, không dựa riêng vào CI.

### Hạn chế của phép so sánh này

- Mô hình là GBM với PCA 16 chiều; chưa phải Transformer, và PCA có thể bỏ sót thông tin; kết luận chưa áp dụng cho kiến trúc Transformer nhận embedding đầy đủ.
- Một lần huấn luyện mỗi phương pháp (GBM xác định); chênh lệch dưới khoảng 0,003 là trong dải nhiễu.
- Chỉ validation, tuổi 1–8 tuần, mục tiêu hai tuần kế tiếp.

## Transformer cold-start (Kaggle version 54, GPU)

Protocol khóa trước khi chạy (commit `09caa64`): `src/models/cold_start_transformer.py`, `src/pipeline/train_cold_start.py`. Mỗi mẫu có token CLS, các tuần đã bán (tuần chưa quan sát bị loại khỏi attention), token ngữ cảnh (tuổi, lịch), và tùy biến thể có token metadata, ảnh, văn bản; kênh vắng mặt bị loại khỏi attention. Siêu tham số: `d_model` 64, 2 lớp, 4 đầu, `d_ff` 128, dropout 0,1, Adam 1e-3, batch 256, tối đa 40 epoch, patience 6; chọn checkpoint theo MAE `log1p` trên validation. 7 biến thể × 5 seed (42–46); Modality Dropout p = 0,2 độc lập cho từng kênh tĩnh. Huấn luyện trên 7.726 sản phẩm train (50.473 mẫu), đánh giá trên validation (25.876 mẫu); test không đọc; thời gian huấn luyện 1.100 giây trên GPU.

MAE log1p (trung bình ± SD qua 5 seed; GBM bước trước: last value 0,679, lịch sử 0,674, lịch sử + metadata 0,628):

| Biến thể | Đủ dữ liệu | Vắng metadata | Vắng ảnh + văn bản | Vắng tất cả (metadata, ảnh, văn bản) |
|:--|--:|--:|--:|--:|
| `sales_only` | 0,6738 ± 0,0080 | – | – | – |
| `sales_meta` | **0,6283** ± 0,0050 | 0,7106 | – | 0,7106 |
| `sales_meta_dropout` | 0,6307 ± 0,0047 | 0,6772 | – | 0,6772 |
| `sales_img_txt` | 0,6428 ± 0,0039 | – | 0,6952 | 0,6952 |
| `sales_img_txt_dropout` | 0,6409 ± 0,0023 | – | 0,6819 | 0,6819 |
| `sales_meta_img_txt` | 0,6323 ± 0,0047 | 0,6565 | 0,6451 | 0,6884 |
| `sales_meta_img_txt_dropout` | 0,6307 ± 0,0046 | 0,6475 | 0,6409 | 0,6851 |

Theo tuổi sản phẩm (đủ dữ liệu), tuổi 1 tuần: sales-only 0,933; `sales_meta` 0,800; `sales_img_txt` 0,827; `sales_meta_img_txt` 0,797 (tuổi ≥ 4 các biến thể gần nhau).

Hiệu MAE log1p ghép cặp A − B (âm: A tốt hơn), trung bình các seed, CI 95% bootstrap theo sản phẩm; "seed" là số seed A tốt hơn B (SD là độ lệch chuẩn của hiệu giữa các seed):

| A − B | Kịch bản | Hiệu | CI 95% | Seed A tốt hơn | SD giữa seed |
|:--|:--|--:|:--|--:|--:|
| `sales_meta` − `sales_only` | đủ | −0,0456 (tuổi 1: −0,133) | [−0,0485; −0,0427] | 5/5 | 0,012 |
| `sales_img_txt` − `sales_only` | đủ | −0,0310 (tuổi 1: −0,106) | [−0,0336; −0,0284] | 5/5 | 0,008 |
| `sales_meta_img_txt` − `sales_meta` | đủ | +0,0041 (tuổi 1: −0,003) | [0,0026; 0,0055] | 2/5 | 0,007 |
| `sales_meta_img_txt_dropout` − `sales_meta_img_txt` | đủ | −0,0016 | [−0,0027; −0,0006] | 3/5 | 0,006 |
| `sales_meta_img_txt_dropout` − `sales_only` | vắng tất cả | +0,0112 | [0,0105; 0,0120] | 0/5 | 0,009 |
| `sales_meta_dropout` − `sales_only` | vắng tất cả | +0,0034 | [0,0027; 0,0041] | 2/5 | 0,015 |

So sánh sau hậu nghiệm (chọn sau khi xem kết quả chính; lưu `transformer_paired_differences_posthoc.csv`), khi **chỉ vắng metadata**:

| A − B | Hiệu | CI 95% | Seed A tốt hơn |
|:--|--:|:--|--:|
| `sales_meta_img_txt_dropout` − `sales_meta_dropout` | −0,0297 (tuổi 1: −0,094) | [−0,0318; −0,0274] | 5/5 |
| `sales_meta_img_txt_dropout` − `sales_only` | −0,0263 (tuổi 1: −0,095) | [−0,0287; −0,0241] | 5/5 |

### Nhận xét

1. **Thông tin tĩnh có ích rõ ở những tuần đầu.** Thêm metadata giảm MAE log1p 6,8% (tuổi 1 tuần: 14,3%), nhất quán 5/5 seed, cùng mức với GBM. Khi không có metadata, ảnh và văn bản một mình đạt khoảng 68% lợi ích đó (0,6428 so với 0,6738 và 0,6283).
2. **Ảnh và văn bản không thêm lợi ích ngoài metadata.** `sales_meta_img_txt` không tốt hơn `sales_meta` (+0,004, chỉ 2/5 seed tốt hơn), khớp kết luận của GBM. Hiệu 0,001–0,005 nằm trong SD giữa seed (0,006–0,008) nên không diễn giải thành ưu thế; khoảng tin cậy bootstrap theo sản phẩm không tính biến thiên khi huấn luyện lại.
3. **Giá trị của đa phương thức nằm ở độ bền.** Khi mất metadata, mô hình có ảnh và văn bản (huấn luyện với Dropout) vẫn tốt hơn sales-only 0,026 (5/5 seed) và tốt hơn mô hình chỉ có metadata 0,030 (5/5 seed), còn mô hình chỉ có metadata tụt về mức sales-only trở xuống (0,677; không Dropout là 0,711, xấu hơn sales-only 0,037). Đây là bằng chứng trực tiếp cho "kênh còn lại bù cho kênh vắng mặt".
4. **Modality Dropout giữ chất lượng khi đủ dữ liệu và giảm thiệt hại khi vắng một phần:** hiệu so với không Dropout là −0,0016 (không có chi phí); khi vắng metadata 0,6565 → 0,6475, khi vắng ảnh và văn bản 0,6451 → 0,6409.
5. **Chưa bền khi vắng đồng thời cả ba kênh.** Với p = 0,2 độc lập, cả ba cùng vắng chỉ xuất hiện khoảng 0,8% số mẫu huấn luyện; kết quả là mô hình đầy đủ vẫn kém sales-only 0,011 (0/5 seed) trong kịch bản này. Mô hình chỉ có metadata và Dropout gần bằng sales-only (+0,003) vì kênh duy nhất vắng 20% thời gian. Cần Dropout theo nhóm (vắng đồng thời nhiều kênh) nếu muốn bền với mất toàn bộ thông tin tĩnh.

### Hạn chế

- Chỉ validation, dùng cho cả chọn checkpoint và báo cáo; các so sánh giữa biến thể dùng cùng quy trình nên công bằng, nhưng số tuyệt đối có thể lạc quan. Tập test cold-start vẫn chưa đọc.
- Huấn luyện trên mẫu train 7.726 sản phẩm (không phải toàn bộ 47.398 sản phẩm ra mắt trong train vì chỉ mẫu này có embedding); cỡ nhỏ có thể làm kênh embedding khó học.
- Một cấu hình siêu tham số, không tinh chỉnh; 5 seed. Hiệu nhỏ hơn khoảng 0,005 không diễn giải được.
- Các so sánh sau hậu nghiệm là thăm dò.

## Protocol đăng ký trước: Dropout theo nhóm, tập huấn luyện mở rộng, đọc test một lần

Viết **trước khi** có kết quả của hai lần chạy dưới đây; chỉ chỉnh sau khi báo rõ.

**Lần chạy A (phát triển, chỉ validation, tập huấn luyện hiện tại 7.726 sản phẩm, 5 seed).** Biến thể mới `sales_meta_img_txt_gdrop{10,20,30}`: Dropout độc lập p = 0,2 cho từng kênh tĩnh cộng việc loại **đồng thời cả ba kênh tĩnh** với xác suất q = 0,1; 0,2; 0,3. So với `sales_only`, `sales_meta_img_txt`, `sales_meta_img_txt_dropout` chạy cùng phiên. **Quy tắc chọn q:** trong các q có MAE log1p (đủ dữ liệu, trung bình 5 seed) không quá `sales_meta_img_txt` + 0,003, chọn q có MAE log1p kịch bản `no_static` thấp nhất; nếu không q nào thỏa thì chọn q = 0,1. Cùng lần chạy trích embedding cho 39.397 sản phẩm train còn lại (ngoài mẫu phân tầng) để mở rộng tập huấn luyện.

**Lần chạy B (cuối).** Huấn luyện trên toàn bộ sản phẩm train (tập mở rộng, siêu tham số không đổi), 5 seed, 6 biến thể: `sales_only`, `sales_meta`, `sales_meta_dropout`, `sales_img_txt_dropout`, `sales_meta_img_txt`, và biến thể gdrop đã chọn (FINAL). Chọn checkpoint theo MAE log1p trên validation. Sau khi huấn luyện, **tập test cold-start được đọc đúng một lần** (`evaluate_cold_start_test.py`, có tệp đánh dấu chặn đọc lặp) với đúng các so sánh đã đăng ký trong `PREREGISTERED`; GBM lịch sử + metadata và last value được tính trên cùng các dòng. Kết quả test được báo cáo bất kể thế nào.

**Giả thuyết và tiêu chí (áp dụng cho validation lần chạy B và cho test):**

| | Giả thuyết | Tiêu chí |
|:--|:--|:--|
| H1 | Metadata có ích | `sales_meta` − `sales_only` < 0 (đủ dữ liệu), ≥ 4/5 seed, cả tất cả tuổi và tuổi 1 |
| H2 | FINAL không kém `sales_meta` khi đủ dữ liệu | FINAL − `sales_meta` ≤ +0,003 |
| H3 | Khi vắng metadata, ảnh và văn bản bù | FINAL tốt hơn `sales_only` và `sales_meta_dropout` ở kịch bản `no_meta`, ≥ 4/5 seed |
| H4 | Khi vắng cả ba kênh tĩnh, FINAL không kém `sales_only` | FINAL − `sales_only` ≤ +0,005 ở kịch bản `no_static` |
| H5 | Dropout theo nhóm không có chi phí | FINAL − `sales_meta_img_txt` ≤ +0,003 (đủ dữ liệu) |

Không đăng ký giả thuyết rằng ảnh và văn bản thêm lợi ích ngoài metadata; chỉ báo cáo thăm dò. Hiệu nhỏ hơn khoảng 0,005 không được diễn giải khi không đạt tiêu chí số seed.

## Kết quả lần chạy A (Kaggle version 55, GPU, validation)

Embedding cho 39.397 sản phẩm train còn lại: kiểm định đạt (ảnh khả dụng 39.359/39.397, văn bản 39.397/39.397). Huấn luyện 5 seed trên tập train hiện tại, MAE log1p validation:

| Biến thể | full | no_meta | no_static |
|:--|--:|--:|--:|
| sales_only | 0,6738 | n/a | n/a |
| sales_meta_img_txt | 0,6323 | 0,6565 | 0,6884 |
| sales_meta_img_txt_dropout (p=0,2) | 0,6307 | 0,6475 | 0,6851 |
| gdrop10 | 0,6312 | 0,6546 | 0,6853 |
| gdrop20 | 0,6323 | 0,6524 | 0,6855 |
| gdrop30 | 0,6301 | 0,6506 | 0,6812 |

Cả ba q đều thỏa điều kiện dữ liệu đủ; theo quy tắc đăng ký trước, q = 0,3 được chọn (`no_static` thấp nhất). Nhận xét: Dropout theo nhóm **không** đưa `no_static` xuống bằng `sales_only` (gdrop30 − sales_only = +0,0074; các q khác +0,0115 và +0,0117), và chênh lệch giữa các biến thể dropout (≤ 0,004) nhỏ hơn độ lệch chuẩn theo seed (0,013-0,016), nên không kết luận được q = 0,3 tốt hơn có ý nghĩa. Nguồn: `results/kaggle-downloads/v55-run-a/results/cold_start_v1_gdrop_dev` (`gdrop_paired.csv`, `selected_variant.json`).

## Hạn chế

- Embedding ảnh/văn bản chỉ được dùng trong GBM và Transformer ở trên; chưa có Transformer huấn luyện trên toàn bộ sản phẩm train.
- Cohort theo "lần bán đầu tiên" nên có thiên lệch quan sát: sản phẩm chưa bán lần nào không xuất hiện.
- Chỉ validation đã được xem. Test cold-start chưa đọc, vì vậy có thể dùng làm gần-holdout sau khi khóa cấu hình.

## Bước tiếp theo

1. Trích embedding CLIP/MiniLM cho `in_embedding_sample` (khoảng 22.800 sản phẩm), sau khi kiểm tra độ phủ ảnh cho sản phẩm mới.
2. Thêm baseline k-NN trên embedding và GBM metadata + embedding; kiểm tra hoán vị embedding.
3. Huấn luyện Transformer sales-only, fusion và Dropout trên cohort này với ≥ 5 seed; chỉ đọc test sau khi khóa cấu hình.
