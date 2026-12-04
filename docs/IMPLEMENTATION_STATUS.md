# Trạng thái Lab 02

## Đã hoàn thành

- **Task 1 — P2PKH: HOÀN THÀNH trên Testnet4.** Alice nhận funding TX `5d4793abd3c06665acb2ea44c64e22d25c9f6d8ce8c57e7625bb1c8d42aca18e` (473,348 sat, confirmed ở block 164740). Giao dịch đã ký, local verify PASS, broadcast và confirmed: TX `d23d31b86112ea5a13cd96c56d903778fbbcbe74e8162f213a537163eddbd3b6`, block 164747. Bob nhận output 30,000 sat; fee 227 sat. Bằng chứng: `task1-evidence.json`.
- **Task 2 — P2SH 2-of-2: HOÀN THÀNH trên Testnet4.** Vault được nạp `279923 sat` (TX `34c02bd3a922cd11cc74a38500c09c788ab470315d1c454078c6769a0f0a3e83`, block 164752). Alice và Bob ký, combine/verify PASS; giao dịch chi TX `68c4d48eb91734f9514038fa2e0b0830403df6594d89983752b7edbc2956ecca` confirmed ở block 164759. Bob nhận `30000 sat`, vault nhận lại `249239 sat`, fee `684 sat`. Bằng chứng: `task2-evidence-confirmed.json`.
- **Task 3 — báo cáo:** đã có dàn ý và checklist; báo cáo cuối chưa hoàn thành.
- **Demo offline:** đã chạy được trên môi trường Python hiện có; demo chỉ dùng dữ liệu cục bộ, không tạo giao dịch blockchain.
- **Test tự động:** chưa chạy lại sau lần dọn project. Lệnh trong ma trận test là hướng dẫn chạy, không phải kết quả hiện tại.

## Còn lại trước khi nộp báo cáo

- Bổ sung thành viên/Group ID, trải nghiệm thật, ảnh đã che thông tin nhạy cảm và nguồn tham khảo vào báo cáo.
- Tạo `Report.pdf` và gói đúng cấu trúc `GroupID/Code`, `GroupID/Report.pdf`, `GroupID.zip` theo đề.

**Trạng thái thực hành:** Task 1 và Task 2 đã hoàn thành, có giao dịch confirmed và evidence JSON. **Trạng thái báo cáo:** chưa sẵn sàng nộp vì còn thiếu thông tin nhóm và Report.pdf hoàn chỉnh. Demo offline không thay thế bằng chứng Testnet.

## Môi trường của máy này

- Thư mục project: `C:\CQ23\BlockChain\Lab02\Lab2_blockchain`.
- Môi trường ảo: `C:\CQ23\BlockChain\Lab02\.venv`.
- Python hiện dùng: 3.12.13 từ `C:\Users\ACER\anaconda3\python.exe`.
- `py` không được cài; chạy lệnh bằng `..\.venv\Scripts\python.exe` từ thư mục project.

## Đã lược bỏ

- Giao diện web offline và backend Regtest, là phần ngoài phạm vi ba task đang làm.
- Đặc tả triển khai nội bộ trùng với tài liệu lab; PDF đề bài vẫn được giữ.

Xem [giao dịch Task 1](https://mempool.space/testnet4/tx/d23d31b86112ea5a13cd96c56d903778fbbcbe74e8162f213a537163eddbd3b6), [giao dịch Task 2](https://mempool.space/testnet4/tx/68c4d48eb91734f9514038fa2e0b0830403df6594d89983752b7edbc2956ecca), lệnh từng bước trong [DEMO_GUIDE.md](DEMO_GUIDE.md), ma trận trong [TEST_PLAN.md](TEST_PLAN.md), và phần chuẩn bị nộp trong [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md).
