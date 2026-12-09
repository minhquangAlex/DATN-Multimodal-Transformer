# Scripts Thao tác & Tiện ích Dự án

Thư mục này chứa các kịch bản tiện ích phục vụ đóng gói dữ liệu, đồng bộ hóa Kaggle, sinh biểu đồ báo cáo, biên soạn khóa luận và kiểm định chất lượng:

## 1. Biên soạn Báo cáo Khóa luận Tốt nghiệp & Trực quan hóa
- `build_expanded_40page_thesis.py`: Trình biên soạn master kết hợp toàn bộ các mô-đun trong `thesis_sections/` để sinh file LaTeX `reports/final/main.tex` (46 trang).
- `thesis_sections/`: Thư mục chứa mã nguồn LaTeX theo từng chương có cấu trúc (`frontmatter.py`, `ch1_intro.py` ... `ch6_conclusion.py`).
- `render_report_figures.py`: Tự động trích xuất artifact kiểm định và kết xuất toàn bộ hệ thống biểu đồ khoa học (PNG 250 DPI & vector SVG) vào `reports/final/assets/` và `docs/figures/`.

## 2. Công cụ Đồng bộ & Notebook Kaggle
- `sync_kaggle.ps1`: Script PowerShell đồng bộ mã nguồn và notebook lên Kaggle Kernel (`alexnguyen147/datn-notebook`).
- `build_combined_kaggle_notebook.py`: Tự động biên soạn các giai đoạn thành notebook tổng hợp master chạy trên Kaggle.
- `prepare_stage5_final_notebook.py`: Cập nhật cấu hình và protocol cho notebook Stage 5 final.

## 3. Đóng gói Artifact & Dữ liệu Thực nghiệm
- `package_paired_evidence_input.py`: Đóng gói các file dự báo phục vụ phân tích ghép cặp Paired Bootstrap.
- `package_temporal_fold_input.py`: Đóng gói dữ liệu các fold hồi cứu theo thời gian (Backtest 2019-W52).
- `package_stage4_source.py`: Đóng gói mã nguồn Stage 4 đưa lên Kaggle Dataset.
- `package_stage5_final_source.py`: Đóng gói mã nguồn Stage 5 final.
- `summarize_stage5.py`: Tổng hợp bảng số liệu trung bình và độ lệch chuẩn của Stage 5.

## 4. Kiểm định & Dashboard
- `add_verified_results_dashboard.py`: Thêm dashboard trực quan hóa kết quả đã kiểm định vào notebook.
- `verify_verified_dashboard.py`: Kiểm tra tính toàn vẹn của dashboard dữ liệu.
- `verify_archived_notebook_replay.py`: Kiểm định khả năng đọc lại chính xác các artifact kết quả cũ.

## 5. Thư mục `archive/`
Chứa các script lịch sử dùng một lần (migration, snapshot, phục hồi checkpoint của các phiên bản cũ v21, v33, v34, và các script builder trung gian của các sprint trước).
