# Transformer cho Dự báo Nhu cầu Bán lẻ trong Điều kiện Thiếu Dữ liệu Đa phương thức

Đồ án tốt nghiệp (`CO4337`). Phát triển mã nguồn cục bộ bằng VS Code; notebook và các thí nghiệm GPU chạy trên Kaggle. Kho mã nguồn bao gồm pipeline Giai đoạn 1–5, khảo sát mở rộng Cold-start (Chương VI), hệ thống minh họa Streamlit (Chương VII) và báo cáo hoàn chỉnh.

## Trạng thái và kết luận hiện tại

| Giai đoạn | Hiện trạng |
|:--|:--|
| 1 — Dữ liệu | Stage 1 v2 có 8.000 sản phẩm, 104 tuần, chọn mẫu chỉ từ giai đoạn train; split 80/12/12 tuần. Quy mô này thấp hơn mục tiêu sơ bộ 10.000–15.000. |
| 2 — Embedding | Có 8.000 vector text và 7.974 vector ảnh đọc được; metadata và validation report đã lưu. Tập đủ hai modality có 7.974 sản phẩm. |
| 3 — Baseline | Run `20260920T085601Z_2c55ebb8` hoàn tất cho 8 mô hình, seed 42/43/44. Baseline xác định được tính lại trên cùng 7.974 sản phẩm để đối chiếu với Stage 4–5. |
| 4 — Transformer đa phương thức | Archive gốc version 21 đã khôi phục đủ sáu mô hình × ba seed, CSV test, checkpoint và dự báo; kết quả chưa cho thấy fusion đủ modality cải thiện MAE so với sales-only. |
| 5 — Thiếu modality | Version 35 hoàn tất huấn luyện và đánh giá ba seed trên 7.974 sản phẩm. Dropout giảm mức suy giảm khi thiếu modality so với huấn luyện đủ modality; chưa chứng minh p=0,3 tốt hơn p=0,2 hoặc fusion tốt hơn sales-only. |
| Mở rộng — Cold-start & Hệ thống minh họa | Khảo sát sản phẩm mới ra mắt (Kaggle version 55–56, đọc tập test một lần, 5 seed) cho thấy metadata giảm MAE log1p rõ rệt và Dropout theo nhóm giữ lợi thế khi mất metadata. Hệ thống minh họa cục bộ (`demo/`) khớp kết quả đã lưu với sai lệch tối đa `7.1e-08`. |

Toàn bộ dữ liệu, mã nguồn và artifact đã hoàn tất cho báo cáo Đồ án tốt nghiệp tại `reports/final/main.pdf`. Archive kết quả Stage 4 đã đầy đủ; một số hash của mã nguồn hiện tại khác mã lúc chạy version 21. Tập test của bài toán warm-start (Stage 4–5) đã được dùng lại trong quá trình phát triển nên các so sánh ghép cặp ở phần này mang tính thăm dò, chưa phải xác nhận độc lập.

## Bắt đầu

```bash
pip install -r requirements.txt
python -m src.pipeline.train_baselines --models zero last_value moving_average
```

Các artifact v2 hiện có trong workspace. Để tạo lại dữ liệu tuần, dùng:

```bash
python -m src.pipeline.run_stage1_stage2
```

Notebook 02 trích xuất embedding; notebook 03 chạy baseline; notebook 04 huấn luyện Transformer; notebook 05 đánh giá missing modality. Xem notebook tổng hợp Kaggle hoặc các notebook giai đoạn riêng trong `notebooks/`.

Để kiểm chứng và chạy hệ thống minh họa (Streamlit):

```bash
pip install -r requirements-demo.txt
python demo/check_demo.py
streamlit run demo/app.py
```

## Tài liệu chính

- [Tổng quan workflow và trạng thái sáu giai đoạn](docs/research_workflow.md)
- [Giai đoạn 1 — dữ liệu và split](docs/stage1_description.md)
- [Giai đoạn 2 — embedding và provenance](docs/stage2_description.md)
- [Giai đoạn 3 — baseline và metric](docs/stage3_description.md)
- [Giai đoạn 4 — kế hoạch thí nghiệm](docs/stage4_plan.md) và [kết quả/giới hạn](docs/stage4_description.md)
- [Giai đoạn 5 — protocol cuối](docs/stage5_final_protocol.md), [kết quả version 35](docs/stage5_final_results_v35.md), [kết quả follow-up version 34](docs/stage5_description.md)
- [Phân tích ghép cặp từ dự báo Stage 4–5](docs/paired_evidence_v1.md)
- [Backtest hồi cứu theo ba mốc thời gian và pilot GPU](docs/temporal_backtest_protocol.md)
- [Hướng dẫn Kaggle](docs/kaggle_workflow.md) và [đồng bộ notebook hiện tại](integrations/kaggle/README.md)
- [Biên bản sửa pipeline v2](docs/revision_v2.md)
- [Báo cáo Đồ án tốt nghiệp PDF](reports/final/main.pdf) và [source LaTeX](reports/final/main.tex)
- [Báo cáo giữa kỳ PDF](reports/midterm/main.pdf) và [source LaTeX](reports/midterm/main.tex)

## Artifact và tái lập

`processed_data/v2/`, `embeddings/v2/` và `results/` chứa dữ liệu cùng kết quả thí nghiệm; không ghép file có hash khác nhau. Mỗi run chính thức cần có `run_config.json` với `status: complete`. Bảng và hình báo cáo phải dẫn về run, seed và protocol cụ thể.

Máy cần XeLaTeX/latexmk để sinh và biên dịch lại báo cáo:

```bash
python scripts/build_expanded_40page_thesis.py
latexmk -xelatex -interaction=nonstopmode -halt-on-error -cd reports/final/main.tex
```

## Cấu trúc thư mục

| Thư mục | Nội dung |
|:--|:--|
| `src/` | Pipeline dữ liệu, embedding, mô hình và đánh giá. |
| `demo/` | Hệ thống minh họa dự báo khi thiếu modality (Streamlit + Plotly). |
| `notebooks/` | Notebook cho từng giai đoạn. |
| `integrations/kaggle/datn-notebook/` | Bản notebook tổng hợp và metadata Kaggle. |
| `processed_data/v2/`, `embeddings/v2/` | Artifact dữ liệu đầu vào đã kiểm định. |
| `results/` | Kết quả từng run, manifest và các lần tải từ Kaggle. |
| `docs/` | Workflow, protocol và mô tả kết quả theo giai đoạn. |
| `reports/` | Báo cáo LaTeX/PDF. |
| `scripts/`, `tests/` | Script đóng gói/đồng bộ và kiểm tra source. |

Giao dịch quan sát là đại diện cho lượng bán theo sản phẩm–tuần; dữ liệu hiện dùng không có tồn kho để suy ra toàn bộ nhu cầu tiềm ẩn.
