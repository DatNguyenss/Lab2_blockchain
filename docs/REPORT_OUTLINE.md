# Dàn ý báo cáo Lab 02 — chưa phải bản nộp

Cập nhật: 04/12/2026 (Asia/Saigon). Đối chiếu mục 7, trang 6 của `Lab 02.pdf`.

## Yêu cầu trong đề

- Tên file `Report.pdf`, tối đa 15 trang, font 12pt.
- Có thông tin thành viên; cấu trúc project; nhận xét thiết kế/triển khai; mô tả chi tiết cách hệ thống chạy và các thành phần tương tác; khó khăn kỹ thuật/thiết kế/tổ chức cùng cách giải quyết; bài học; tất cả đường dẫn và sách liên quan.
- Không chèn source code. Có thể viết tiếng Việt hoặc tiếng Anh.
- Đặt trong thư mục Group ID và nén thư mục thành `GroupID.zip`.
- Đề ghi cụm “single page” ngay sau giới hạn 15 trang. Cụm này chưa rõ; đề không nói khổ giấy hay số cột. Hỏi giảng viên nếu cách dàn trang phụ thuộc vào yêu cầu đó, đừng tự coi là giới hạn một trang.

## Dàn ý gợi ý

| Phần | Nội dung cần viết bằng kết quả thật |
|---|---|
| Bìa | Tên môn/lab, Group ID, tên và mã số sinh viên của từng thành viên |
| Mục tiêu | Bitcoin Script, mục tiêu ba task và kiến thức cần hiểu |
| Cấu trúc project | Vai trò của CLI, ví, transaction, Script verifier, backend và lưu trữ |
| Task 1 — P2PKH | Tạo địa chỉ, funding UTXO, locking/unlocking script, ký, verify và kết quả Testnet thật |
| Task 2 — P2SH 2-of-2 | Hai public key, redeemScript, địa chỉ vault, funding, hai chữ ký, verify và kết quả Testnet thật |
| Thiết kế và vận hành | Luồng dữ liệu giữa các thành phần; vì sao tách public key, private key và giao dịch |
| Khó khăn, bài học | Vấn đề nhóm thực sự gặp, cách xử lý và điều đã học |
| Tham khảo | PDF đề, sách và mọi đường dẫn/dự án đã dùng |

Dàn ý này chưa có Group ID, tên thành viên, ảnh báo cáo hoặc trải nghiệm cá nhân. **Task 1 và Task 2 đã chạy thật và confirmed trên Testnet4:**

- Task 1 funding: 473,348 sat, block 164740. Alice gửi Bob 30,000 sat, nhận lại 443,121 sat tiền thừa; phí 227 sat. TXID `d23d31b86112ea5a13cd96c56d903778fbbcbe74e8162f213a537163eddbd3b6`, block 164747. [Mở trên Mempool.space](https://mempool.space/testnet4/tx/d23d31b86112ea5a13cd96c56d903778fbbcbe74e8162f213a537163eddbd3b6); evidence `task1-evidence.json`.
- Task 2 funding vault: 279,923 sat, block 164752. Alice và Bob cùng ký để vault gửi Bob 30,000 sat; 249,239 sat còn lại về vault; phí 684 sat. TXID `68c4d48eb91734f9514038fa2e0b0830403df6594d89983752b7edbc2956ecca`, block 164759. [Mở trên Mempool.space](https://mempool.space/testnet4/tx/68c4d48eb91734f9514038fa2e0b0830403df6594d89983752b7edbc2956ecca); evidence `task2-evidence-confirmed.json`.

Các khó khăn đã gặp có thể mô tả bằng trải nghiệm thật: Python Launcher `py` không có trên máy; gọi pip từ sai thư mục làm không tìm thấy `requirements.txt`; faucet Mempool.space từ chối tài khoản nên phải dùng faucet Testnet4 khác; giao dịch ban đầu ở mempool và cần chờ xác nhận. Diễn đạt lại bằng lời của nhóm và chỉ đưa điều nhóm thực sự quan sát. Demo offline là kết quả local; ghi riêng với giao dịch public.

Ảnh minh họa chỉ dùng ảnh terminal/explorer thật đã che dữ liệu không nên công khai. Không đưa WIF, secrets, file khóa, mã nguồn hoặc ảnh chụp source vào báo cáo. Chỉ xuất bản nộp `Report.pdf` khi nội dung đã hoàn tất, không còn placeholder và đúng giới hạn trang/font.
