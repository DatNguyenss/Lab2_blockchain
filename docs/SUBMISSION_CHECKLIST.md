# Checklist đóng gói — NOT_READY_FOR_SUBMISSION

Hiện chưa có Group ID/thành viên, bằng chứng public testnet và Report.pdf cuối.
Không tạo ZIP có tên giả, không nộp LMS/email tự động.

- [x] Có project CLI Python, requirements pin và tests.
- [x] Có hướng dẫn cài/chạy, theory, demo, test plan, status, troubleshooting.
- [ ] Sinh viên chạy lại và hiểu source; xác nhận dùng AI được môn học cho phép.
- [ ] Task 1: funding/spending TXID public thật, Bob output và confirmation.
- [ ] Task 2: funding/spending TXID public thật, hai chữ ký và confirmation.
- [ ] Cung cấp Group ID, tên/MSSV, trường/khoa.
- [ ] Viết trải nghiệm cá nhân, bổ sung hình thật đã sanitize.
- [ ] Render Report.pdf ≤15 trang, font 12pt, đúng yêu cầu single page được làm rõ.
- [ ] Báo cáo không có source code/ảnh source, WIF, thông tin bí mật.
- [ ] Tạo `<GroupID>/Code/` chỉ source/test/docs/requirements cần thiết và
      `<GroupID>/Report.pdf`, nén thành `<GroupID>.zip`.
- [ ] Loại `.git`, `.venv*`, `.env`, `data`, logs riêng, RPC cookie, keys, partials,
      raw signed draft chưa broadcast, backups, caches, local-regtest-node.
- [ ] Kiểm tra archive entries; giải nén ở thư mục tạm, cài và chạy lại, mở PDF
      kiểm tra số trang/font/ảnh/tiếng Việt. Không xóa repo gốc.

`docs/validation/` chỉ chứa kết quả kiểm tra thật không có secret; xem lại trước
đưa vào bài nộp. PDF đề có thể giữ làm tham chiếu local, chỉ đưa vào Code nếu
quy định giảng viên cho phép. Không gắn nhãn READY khi checklist bắt buộc còn trống.
