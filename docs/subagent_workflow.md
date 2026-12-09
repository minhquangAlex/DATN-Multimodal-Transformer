# Hệ thống subagent của project

Codex đọc `.codex/agents/*.toml` khi mở project được tin cậy. `AGENTS.md` ở thư mục gốc hướng dẫn cách điều phối. Bốn custom skill trong `custom-skills/` cung cấp quy trình chi tiết; file TOML định nghĩa vai trò và phạm vi, không thay thế skill.

| Vai trò | Khi dùng | Quyền sửa theo quy trình |
|:--|:--|:--|
| `retail_data` | Kiểm tra Stage 1–2, cohort, split, ảnh/text và hash | Chỉ file dữ liệu/feature được giao cụ thể |
| `retail_kaggle` | Sửa model/pipeline, notebook, smoke/pilot/run Kaggle | Source và notebook được giao; một người sửa notebook tổng hợp |
| `retail_eval` | Review độc lập code và kết quả Stage 3–5 | Chỉ đọc |
| `retail_report` | Viết Stage 6, bảng, hình, LaTeX/slide | Chỉ báo cáo/tài liệu được giao |

## Cách gọi trong chat

Ví dụ: “Hãy dùng `retail_data` kiểm tra provenance của Stage 1–2 và `retail_eval` rà leakage độc lập. Chờ cả hai, rồi tổng hợp các điểm chưa chắc chắn.”

Ví dụ cho một thay đổi có chạy thử: “Giao `retail_kaggle` sửa notebook 05 và smoke test; sau đó giao `retail_eval` kiểm định artifact. Chỉ cập nhật báo cáo khi kết quả đã xác minh.”

Nếu ứng dụng Codex hiện tại chưa liệt kê được vai trò tùy chỉnh, hãy đóng và mở lại project/chat; vẫn có thể giao cùng phạm vi bằng tên vai trò và các file TOML làm chỉ dẫn. Cấu hình project đặt giới hạn ba subagent hoạt động đồng thời; vì các agent dùng chung thư mục, không giao hai người sửa cùng file. Việc tạo file cấu hình không tự chạy Kaggle, không cấp thêm quyền bên ngoài và không tự kích hoạt một thí nghiệm.
