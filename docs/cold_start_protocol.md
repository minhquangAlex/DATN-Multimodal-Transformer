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

### Kết quả lần chạy B và lần đọc test duy nhất (Kaggle version 56, GPU)

Huấn luyện 6 biến thể × 5 seed (42-46) trên toàn bộ 47.398 sản phẩm train; checkpoint chọn theo validation. Test cold-start được đọc đúng một lần (`test_evaluation_marker.json`, fingerprint checkpoint `7017ab81...`). Test được đánh giá trên các sản phẩm test thuộc mẫu embedding phân tầng: 7.999/8.687 sản phẩm, 24.532 mẫu (6.328 sản phẩm có ít nhất một mẫu hợp lệ); GBM và last value được chấm trên đúng các dòng này. Nguồn: `results/kaggle-downloads/v56-run-b/results/cold_start_v1_final` và `cold_start_v1_test`.

MAE log1p, trung bình 5 seed:

| Biến thể | Validation full | Validation no_meta | Validation no_static | Test full | Test no_meta | Test no_static |
|:--|--:|--:|--:|--:|--:|--:|
| last_value | | | | 0,6304 | | |
| gbm_hm (lịch sử + metadata) | | | | 0,5621 | | |
| sales_only | 0,6761 | | | 0,6170 | | |
| sales_meta | 0,6192 | 0,6965 | 0,6965 | 0,5639 | 0,6522 | 0,6522 |
| sales_meta_dropout | 0,6198 | 0,6757 | 0,6757 | 0,5669 | 0,6166 | 0,6166 |
| sales_img_txt_dropout | 0,6256 | | 0,6744 | 0,5726 | | 0,6168 |
| sales_meta_img_txt | 0,6192 | 0,6652 | 0,6799 | 0,5641 | 0,6114 | 0,6371 |
| sales_meta_img_txt_gdrop30 (FINAL) | 0,6150 | 0,6329 | 0,6675 | 0,5609 | 0,5756 | 0,6083 |

Hiệu ghép cặp (A − B trên MAE log1p, âm là A tốt hơn; mean, số seed A tốt hơn, SD theo seed):

| Giả thuyết | Validation | Test | Kết luận |
|:--|:--|:--|:--|
| H1 `sales_meta` − `sales_only` (tất cả tuổi) | −0,0569, 5/5, 0,0032 | −0,0531, 5/5, 0,0040 | Đạt |
| H1 tuổi 1 | −0,1607, 5/5, 0,0054 | −0,1380, 5/5, 0,0068 | Đạt |
| H2 FINAL − `sales_meta` (≤ +0,003) | −0,0042, 4/5, 0,0135 | −0,0029, 3/5, 0,0081 | Đạt theo ngưỡng; không diễn giải là cải thiện (hiệu < 0,005, 3/5 seed trên test) |
| H3 FINAL (no_meta) − `sales_only` | −0,0432, 5/5, 0,0179 | −0,0414, 5/5, 0,0085 | Đạt |
| H3 FINAL (no_meta) − `sales_meta_dropout` (no_meta) | −0,0428, 5/5, 0,0166 | −0,0410, 5/5, 0,0062 | Đạt |
| H4 FINAL (no_static) − `sales_only` (≤ +0,005) | −0,0086, 4/5, 0,0106 | −0,0087, 5/5, 0,0068 | Đạt; chênh lệch nhỏ |
| H5 FINAL − `sales_meta_img_txt` (≤ +0,003) | −0,0042, 3/5, 0,0122 | −0,0032, 4/5, 0,0074 | Đạt theo ngưỡng; không diễn giải là cải thiện |

So với baseline trên test (cùng dòng): FINAL − `gbm_hm` = −0,0012 (CI bootstrap [−0,0035; +0,0013], 3/5 seed); FINAL − `last_value` = −0,0695 (5/5). Tức Transformer cold-start **không thắng ổn định** GBM lịch sử + metadata. `sales_img_txt_dropout` − `sales_only` = −0,0444 (5/5) khi đủ dữ liệu: ảnh và văn bản không có metadata vẫn có ích ở cold-start.

### Nhận xét

- **Đạt cả năm tiêu chí đã đăng ký trên cả validation và test**, nhưng H2, H4, H5 đạt vì ngưỡng cho phép sai khác nhỏ, không vì có cải thiện có ý nghĩa. Lợi ích chính và ổn định là của metadata (H1, nhất là ở tuổi 1) và của bù kênh khi vắng metadata (H3).
- Kết luận của lần chạy A (`no_static` kém `sales_only` với tập train nhỏ) **đã đổi** khi tập huấn luyện mở rộng 6 lần: FINAL tốt hơn `sales_only` 0,009 ở `no_static`. Chưa tách được nguyên nhân giữa tập lớn hơn và Dropout theo nhóm, vì `sales_meta_img_txt` không dùng Dropout theo nhóm kém hơn ở `no_static` (0,6799 trên validation) nhưng không có đối chứng gdrop trên tập nhỏ khác ngoài lần A.
- Không có bằng chứng rằng ảnh và văn bản cải thiện khi đã có metadata (`sales_meta_img_txt` − `sales_meta` = 0,0000 trên validation), và Transformer không vượt GBM. Dữ liệu vẫn là lượng bán quan sát, không có tồn kho; các kết luận này chỉ áp dụng cho cohort cold-start theo tuần ra mắt.
- Đây là tập test lịch sử đọc một lần, không phải holdout ngoài thời gian; mẫu test là mẫu phân tầng 7.999/8.687 sản phẩm.

## Hạn chế

- Cohort theo "lần bán đầu tiên" nên có thiên lệch quan sát: sản phẩm chưa bán lần nào không xuất hiện.
- Test chỉ gồm sản phẩm thuộc mẫu embedding phân tầng và đã được đọc một lần; mọi điều chỉnh sau đó không còn là kiểm định độc lập.
- Bootstrap theo sản phẩm bỏ qua biến thiên huấn luyện; đánh giá theo SD giữa các seed.
- Một cấu hình, một lần chạy cho từng cỡ tập train; nguyên nhân giữa dữ liệu nhiều hơn và Dropout theo nhóm chưa tách.
