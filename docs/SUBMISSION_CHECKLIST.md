# Checklist đóng gói — NOT_READY_FOR_SUBMISSION

Task 1 và Task 2 đều đã có bằng chứng Testnet4 confirmed. Hiện chưa có Group ID/thành viên và Report.pdf cuối.
Chưa đóng gói vì chưa có Group ID và báo cáo cuối.

- [x] Có project CLI Python, requirements pin và tests.
- [x] Có hướng dẫn cài/chạy, theory, demo, test plan, status, troubleshooting.
- [ ] Sinh viên chạy lại và hiểu source; xác nhận dùng AI được môn học cho phép.
- [x] Task 1: funding/spending TXID Testnet4 thật; Bob output 30,000 sat và confirmation đã đối chiếu; evidence ở `task1-evidence.json`.
- [x] Task 2: funding/spending TXID Testnet4 thật, hai chữ ký, output Bob 30,000 sat và confirmation; evidence ở `task2-evidence-confirmed.json`.
- [ ] Cung cấp Group ID, tên/MSSV, trường/khoa.
- [ ] Viết trải nghiệm cá nhân, bổ sung ảnh thật và che thông tin nhạy cảm.
- [ ] Report.pdf tối đa 15 trang, font 12pt; đã làm rõ cụm “single page” với giảng viên nếu ảnh hưởng cách dàn trang.
- [ ] Báo cáo có thông tin nhóm, cấu trúc project, thiết kế, mô tả chi tiết cách hệ thống hoạt động, khó khăn và cách khắc phục, bài học, mọi link/sách đã dùng; viết tiếng Việt hoặc tiếng Anh.
- [ ] Báo cáo không có source code/ảnh source, WIF, thông tin bí mật.
- [ ] Tạo `<GroupID>/Code/` chỉ source/test/docs/requirements cần thiết và
      `<GroupID>/Report.pdf`, nén thành `<GroupID>.zip`.
- [ ] Loại `.git`, `.venv*`, `.env`, `data`, logs riêng, RPC cookie, keys, partials,
      raw signed draft chưa broadcast, backups, caches.
- [ ] Kiểm tra archive entries; giải nén ở thư mục tạm, cài và chạy lại, mở PDF
      kiểm tra số trang/font/ảnh/tiếng Việt. Không xóa repo gốc.

PDF đề có thể giữ làm tham chiếu local; chỉ đưa vào Code nếu quy định giảng viên
cho phép. Cụm “single page” trong PDF chưa rõ bên cạnh giới hạn 15 trang; không
tự diễn giải thành báo cáo một trang. Không gắn nhãn READY khi mục bắt buộc còn trống.

PDF không yêu cầu nộp lịch sử lệnh CMD. Lưu TXID, đường dẫn explorer và evidence JSON làm tư liệu để viết báo cáo; trong báo cáo ghi kết quả thật và giải thích luồng, không dán toàn bộ terminal log. Có thể nộp một bản evidence JSON đã confirmed trong `Code` nếu giảng viên cho phép; không cần nộp nhiều bản JSON trùng nhau.
