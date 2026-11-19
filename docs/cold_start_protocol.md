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

## Hạn chế

- Chưa có embedding ảnh/văn bản; chưa có mô hình Transformer cho cohort này.
- Cohort theo "lần bán đầu tiên" nên có thiên lệch quan sát: sản phẩm chưa bán lần nào không xuất hiện.
- Chỉ validation đã được xem. Test cold-start chưa đọc, vì vậy có thể dùng làm gần-holdout sau khi khóa cấu hình.

## Bước tiếp theo

1. Trích embedding CLIP/MiniLM cho `in_embedding_sample` (khoảng 22.800 sản phẩm), sau khi kiểm tra độ phủ ảnh cho sản phẩm mới.
2. Thêm baseline k-NN trên embedding và GBM metadata + embedding; kiểm tra hoán vị embedding.
3. Huấn luyện Transformer sales-only, fusion và Dropout trên cohort này với ≥ 5 seed; chỉ đọc test sau khi khóa cấu hình.
