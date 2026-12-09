# Điều phối subagent cho đồ án DATN

Đọc `README.md` và protocol liên quan trước khi giao việc. Các vai trò dự án nằm trong `.codex/agents/`: `retail_data`, `retail_kaggle`, `retail_eval`, `retail_report`. Chỉ gọi subagent khi nhiệm vụ đủ lớn hoặc độc lập để hưởng lợi từ việc phân công; việc nhỏ làm trực tiếp.

## Cách phân công

1. Agent chính chốt mục tiêu, phạm vi file, artifact đầu vào, tiêu chí hoàn thành và quyền Kaggle/GPU hiện có.
2. Giao Stage 1–2 cho `retail_data`; triển khai Stage 3–5 và đồng bộ Kaggle cho `retail_kaggle`; kiểm định độc lập cho `retail_eval`; viết báo cáo Giai đoạn 6 cho `retail_report`.
3. Có thể cho `retail_data` và `retail_eval` đọc song song. Các bước phụ thuộc phải tuần tự: triển khai → kiểm định → báo cáo. Chỉ một agent sửa một file hoặc notebook tại một thời điểm.
4. Agent chính tổng hợp, kiểm tra diff và kết quả, giải quyết bất đồng dựa trên artifact gốc rồi mới báo người dùng. Không dùng câu trả lời của subagent thay cho bằng chứng.

## Bất biến nghiên cứu

- Không để tuần tương lai tham gia chọn sản phẩm, chuẩn hóa hoặc chọn checkpoint. So sánh mô hình chỉ khi cùng cohort, split, L/H, target transform, metric và protocol; nếu khác phải ghi rõ.
- Nguồn chính cho số liệu là run hoàn tất với `run_config.json`, CSV/dự báo, metadata và hash. Tách rõ pilot, validation, test lịch sử và holdout độc lập. Không bịa số liệu hoặc biến kết quả âm thành tuyên bố ưu thế.
- Dữ liệu hiện dùng là lượng bán quan sát, không có tồn kho để suy ra toàn bộ nhu cầu tiềm ẩn. Giữ nguyên kết luận hiện có: Stage 4–5 chưa chứng minh fusion đủ ảnh/text tốt hơn sales-only, và p=0,3 hoặc mask học được chưa thắng ổn định p=0,2.
- Giữ nguyên thay đổi chưa commit của người dùng. Không xóa/ghi đè archive, checkpoint, notebook output hoặc artifact cũ. Không push GitHub nếu chưa có xác nhận cho lượt push đó.
- Trước run GPU lớn, kiểm tra đầu vào và ước lượng chi phí; chỉ chạy khi yêu cầu hiện tại cho phép. Tác vụ Kaggle ngoài phạm vi được giao phải chuyển về agent chính.

## Bàn giao bắt buộc

Mỗi subagent trả: việc đã làm, đường dẫn file/artifact, kiểm tra đã chạy, kết quả định lượng có nguồn, giới hạn và việc còn lại. Agent kiểm định giữ vai trò đọc độc lập; không tự sửa lỗi do agent triển khai tạo ra, mà gửi phát hiện để agent chính phân công sửa và kiểm tra lại.
