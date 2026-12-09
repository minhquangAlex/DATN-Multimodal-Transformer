# Workflow tổng thể và trạng thái đồ án

Tài liệu này là trang tổng quan. Protocol, thông số và kết quả chi tiết được giữ ở tài liệu riêng của từng giai đoạn để tránh lặp số liệu.

```mermaid
flowchart LR
    S1["1. Dữ liệu<br/>8.000 sản phẩm"] --> S2["2. Embedding<br/>7.974 đủ ảnh/text"]
    S1 --> S3["3. Baseline<br/>run hoàn tất, 3 seed"]
    S2 --> S3
    S3 --> S4["4. Multimodal Transformer<br/>archive gốc v21 đã khôi phục"]
    S4 --> S5["5. Missing modality<br/>version 35 hoàn tất"]
    S5 --> S6["6. Báo cáo và kết luận<br/>có thể bắt đầu"]
```

## Trạng thái thực nghiệm

| Giai đoạn | Artifact chính | Đánh giá |
|:--|:--|:--|
| 1 | `processed_data/v2/stage1_summary.json`, index và selected articles | 8.000 sản phẩm; 104 tuần; chọn từ train; split 80/12/12. Mục tiêu sơ bộ 10.000–15.000 chưa đạt. |
| 2 | `embeddings/v2/metadata.json`, `availability.csv`, validation report | 8.000 text embedding; 7.974 ảnh đọc được; 7.974 sản phẩm đủ cả hai nguồn. |
| 3 | `results/v2/stage3_full_baselines_ablation/` | `status: complete`, 8 mô hình; learning models có ba seed. Kết quả này dùng 8.000 sản phẩm. |
| 4 | `results/stage4-v21-original/`, `results/kaggle-downloads/stage4-robustness-3seed/` | Có archive gốc run sáu cấu hình, metric test, dự báo, checkpoint và độ nhạy ba seed. Mã nguồn hiện tại có vài hash khác mã lúc chạy v21; cần giữ phiên bản nguồn lịch sử khi muốn tái lập quá trình huấn luyện. |
| 5 | `results/stage5-v35/extracted/`, `docs/stage5_final_results_v35.md` | Training, reanalysis, paired comparison và final manifest đều `complete`; ba seed, cùng cohort Stage 4. |

## Kết luận được hỗ trợ

- `fusion_full` chưa cải thiện MAE trung bình so với `fusion_sales` trên cùng tập: khoảng 0,9270 so với 0,9245.
- Phân tích dự báo ghép cặp trên cùng sản phẩm/tuần/horizon giữ nguyên kết luận này; xem [bảng ghép cặp](paired_evidence_v1.md).
- Modality dropout p=0,2 và p=0,3 giảm suy giảm khi thiếu ảnh/text so với mô hình chỉ được huấn luyện đủ modality. p=0,3 chưa thắng ổn định p=0,2.
- Đây là kết quả trên cùng test đã được dùng trong quá trình phát triển. Báo cáo cần gọi đây là đánh giá tiến độ, không phải test độc lập cuối cùng.
- Không có dữ liệu tồn kho; dự báo nhắm đến lượng bán quan sát, không khẳng định ước lượng được nhu cầu tiềm ẩn khi hết hàng.

## Liên kết tài liệu chuẩn

- [Giai đoạn 1](stage1_description.md), [Giai đoạn 2](stage2_description.md), [Giai đoạn 3](stage3_description.md)
- [Kế hoạch Stage 4](stage4_plan.md), [kết quả Stage 4](stage4_description.md)
- [Protocol Stage 5](stage5_final_protocol.md), [kết quả Stage 5 version 35](stage5_final_results_v35.md), [follow-up version 34](stage5_description.md)
- [Hướng dẫn chạy trên Kaggle](kaggle_workflow.md)
