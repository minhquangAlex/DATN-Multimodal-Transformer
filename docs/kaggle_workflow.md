# Hướng dẫn chạy các giai đoạn trên Kaggle

Notebook tổng hợp riêng tư hiện ở [DATN_Notebook](https://www.kaggle.com/code/alexnguyen147/datn-notebook). Bản local và metadata nằm trong `integrations/kaggle/datn-notebook/`; lịch sử version, source dataset và lệnh đồng bộ được ghi tại [README tích hợp Kaggle](../integrations/kaggle/README.md).

## Đầu vào

- Stage 1 v2: `selected_articles.csv`, `dataset_index.csv`, `stage1_summary.json`.
- Embedding v2: `image/`, `text/`, `availability.csv`, `metadata.json`, validation report.
- Source thống nhất: dataset Kaggle `alexnguyen147/hm-datn-source-combined-v1`.
- Ảnh gốc cần thiết khi chạy lại Stage 2; checkpoint version 33 chỉ cần cho các cell follow-up tương ứng của Stage 5.

Các input hiện tại đã được gắn vào notebook. Không chạy lại trích xuất hoặc huấn luyện chỉ để xem các metric đã lưu. Các cờ đều tắt mặc định; bật cờ chỉ khi chủ động tạo run mới. Kiểm tra accelerator thực tế trước khi dùng GPU.

**Chạy lại để xem kết quả cũ:** notebook tổng hợp ở chế độ mặc định sẽ đọc bảng Stage 3, pilot và archive gốc Stage 4 version 21, checkpoint cùng lịch sử học Stage 5 version 33, rồi các bảng phân tích version 34–35. Dùng **Save & Run All** trên CPU khi chỉ cần trình bày. Các cell hiển thị metric cũ ghi run/version nguồn; việc chạy lại không tạo metric mới. Dataset source `hm-datn-source-combined-v1` chứa `reference/verified/` và manifest SHA256; dataset riêng tư `hm-datn-stage4-v21-full-output` cung cấp CSV test, dự báo, lịch sử học và checkpoint cho Stage 4; `hm-stage5-v33-checkpoints` cung cấp lịch sử học và checkpoint cho Stage 5.

Archive gốc sáu mô hình Stage 4 version 21 có `run_config.json`, CSV test theo seed, 18 checkpoint và 18 tệp dự báo. Notebook kiểm SHA256 từng tệp theo `archive_manifest.json` trước khi hiển thị bảng hay vẽ biểu đồ. Dataset này chứa kết quả huấn luyện cũ; việc Save Version ở chế độ xem lại không tạo run huấn luyện mới.

Mục **Phân tích ghép cặp bổ sung** cần dataset riêng tư `alexnguyen147/hm-datn-stage5-v35-predictions`, chứa archive nguyên byte của dự báo Stage 5 version 35. Notebook kiểm hash archive và từng tệp, rồi tính lại 90 so sánh theo seed với dự báo gốc Stage 4. Bảng và hình là phân tích lại test lịch sử, không tạo một test độc lập hoặc huấn luyện mới; xem [protocol và kết quả](paired_evidence_v1.md).

## Các bước chạy

1. **Stage 1:** dùng `notebooks/01` hoặc hàm `src.pipeline.run_stage1_stage2`; tạo dữ liệu mới sẽ đổi hash và buộc chạy lại các bước phụ thuộc.
2. **Stage 2:** dùng `notebooks/02_MultiModal_Vector.ipynb`; kiểm tra ảnh thật, availability và hash trước khi tải archive embedding về.
3. **Stage 3:** dùng `notebooks/03_baselines.ipynb`; giữ cố định split, L=12, H=2 và `log1p` khi so sánh với các run hiện có.
4. **Stage 4–5:** dùng notebook tổng hợp hoặc notebook riêng giai đoạn. Đối chiếu protocol/result docs trước khi chạy; full run tốn GPU và các metric test hiện tại đã được dùng trong quá trình phát triển.

Kaggle `Save & Run All` có thể chạy toàn notebook; các flag tắt không chạy các tác vụ train/extraction nhưng vẫn thực thi cell kiểm tra và hiển thị. Chỉ báo cáo run là hoàn tất khi manifest của nó ghi `status: complete`.

```powershell
powershell -ExecutionPolicy Bypass -File scripts\sync_kaggle.ps1 status
powershell -ExecutionPolicy Bypass -File scripts\sync_kaggle.ps1 pull
powershell -ExecutionPolicy Bypass -File scripts\sync_kaggle.ps1 save -TimeoutSeconds 3600
```

`save` tạo version mới và chạy notebook; không dùng lệnh đó để chỉ tải mã nếu không muốn khởi chạy. Xem [protocol Stage 4](stage4_description.md), [protocol Stage 5](stage5_final_protocol.md) và [kết quả Stage 5](stage5_final_results_v35.md).
