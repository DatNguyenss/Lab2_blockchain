# Dàn ý báo cáo — CHƯA SẴN SÀNG NỘP

Ngày bàn giao: 26/11/2026, Asia/Saigon. Đây là nguồn dàn ý, chưa tạo Report.pdf cuối.
Nguồn quy định: `Lab 02.pdf` §7 tr. 6; tối đa 15 trang, font 12pt. Dùng A4 một
cột như phương án mặc định; cụm “single page” cần đối chiếu cách giảng viên hiểu.
Không chèn source code hoặc ảnh chụp source code. Opcode/stack, sơ đồ và hình thực
nghiệm phù hợp; không đưa WIF/secret.

| Phần | Trang dự kiến | Nội dung cần hoàn thiện |
|---|---:|---|
| Bìa | 1 | Trường/khoa/môn, Group ID, họ tên/MSSV: [SINH VIÊN BỔ SUNG] |
| Mục lục | 1 | Cập nhật sau dàn trang |
| 1. Mục tiêu và bản chất | 2 | UTXO, key/address, Script, SIGHASH_ALL; dựa THEORY |
| 2. Thiết kế | 2 | Module, một input, backend, tách secrets, draft/partial flow |
| 3. Task 1 | 3 | Lock/unlock, trace, funding/spending và Bob output thật |
| 4. Task 2 | 3 | Redeem/P2SH, 1/2 fail, 2/2 pass, public evidence thật |
| 5. Kiểm thử và bảo mật | 1 | Kết quả từ log thật, tradeoffs, local/node/public khác nhau |
| 6. Khó khăn và bài học | 1 | Lỗi Windows đã ghi; trải nghiệm sinh viên tự bổ sung |
| Tài liệu tham khảo | 1 | PDF, đặc tả, links thực dùng trong README, khai báo AI |
| Tổng | 15 | Có thể rút gọn, không vượt |

## Các chỗ phải bổ sung bằng dữ liệu thật

- Thành viên/Group ID/trường/khoa: `[SINH VIÊN BỔ SUNG]`.
- Task 1 funding: `[PENDING TESTNET EVIDENCE: txid, vout, value, height]`.
- Task 1 spending: `[PENDING TESTNET EVIDENCE: txid, Bob output, fee, status]`.
- Task 2 funding/spending: `[PENDING TESTNET EVIDENCE]`.
- Hình terminal/explorer thật: danh sách ở DEMO_GUIDE; chưa có ảnh public.
- Regtest: hiện SKIPPED; chỉ thay bằng PASS_REGTEST sau chạy log thật.
- Bài học/trải nghiệm cá nhân: `[SINH VIÊN TỰ VIẾT SAU KHI CHẠY]`.

Trình bày kết quả offline và public trong hai cột riêng. Dùng số test thực tế ở
status/log, không tự biến fixture TXID thành public TXID. Phân tích lộ khóa, mất
khóa, tamper và double-spend theo THEORY; phân biệt test thực với suy luận.

Các nguồn liên quan phải được liệt kê đầy đủ (README có link), ghi chính xác
btclib/ecc version. Mô tả việc dùng Codex theo quy định môn; sinh viên tự kiểm
chứng và có khả năng giải thích khi vấn đáp.

Chỉ xuất **Report.pdf** khi đủ dữ liệu, kiểm tra ≤15 trang/12pt/hình/tiếng Việt.
Nếu làm nháp trước, đặt **Report_DRAFT.pdf**, ghi rõ pending. Không tạo PDF nộp
cuối hoặc ZIP cuối từ dàn ý còn placeholder.
