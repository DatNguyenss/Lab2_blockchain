# Lỗi thực tế và cách xử lý

## Đã gặp khi triển khai

1. Workspace chưa là Git repository: `git status --short` báo `fatal: not a git
   repository`. Giữ nguyên hai file đề, tạo source trực tiếp; không tự tạo commit
   hay tuyên bố git diff sạch.
2. Python 3.11.6 + `python-bitcoinlib==0.12.2`: import `bitcoin.wallet` lỗi
   `TypeError: argument of type 'NoneType' is not iterable` tại
   `ctypes.cdll.LoadLibrary(ctypes.util.find_library(...))`. Đã xác nhận có
   libcrypto-3.dll của Python nhưng library discovery không tương thích. Dùng
   `btclib==2026.11.14`/`ecc==2026.11.14`, kiểm tra P2PKH/P2SH bằng tests thật.
   Không monkeypatch DLL discovery, thay DLL hệ thống hoặc tắt TLS.
3. API btclib dùng properties `is_segwit`/`is_coinbase`, không phải hàm; TxOut là
   frozen dataclass. Đã sửa gọi property và dùng `dataclasses.replace` khi tạo
   negative tampered transaction; regression tests pass.
4. Chưa có `bitcoind` trong PATH; integration skip rõ ràng. Muốn chạy: cài Core từ
   nguồn chính thức, node regtest riêng, theo REGTEST_GUIDE.

## Tình huống dự phòng (không tuyên bố đã gặp)

| Tình huống | Cách xử lý |
|---|---|
| PowerShell chặn Activate.ps1 | Dùng trực tiếp .venv/Scripts/python.exe; không đổi policy |
| Faucet không cấp / CAPTCHA / hết hạn mức | Sinh viên thao tác thủ công, chờ; giữ PENDING_FUNDING |
| Faucet từ chối P2SH | Funding qua ví lab bằng giao dịch riêng; ghi đường đi, đối chiếu yêu cầu giảng viên |
| Không thấy UTXO | Kiểm tra network/address/funding TXID và confirmation; không tự nhập amount giả |
| Fee recommended > 100 | Không tự nới giới hạn; đợi mạng hoặc đánh giá lại cấu hình/lab |
| Amount và fee không đủ / change dust | Giảm amount hợp lý, spend-all hoặc explicit absorb-dust; xem preview |
| POST timeout / TXID mismatch | Giữ UNKNOWN; tra local TXID/status/explorer, không tự gửi lại |
| Draft thay đổi sau ký | Build draft mới và ký lại cả hai bên, không sửa draft_id để tái dùng chữ ký |
| JSON corrupt | Giữ file lỗi, khôi phục backup đã kiểm tra; không tự xóa/reset |
| Alias đã tồn tại | Dùng wallet show/list; không ghi đè khóa funded |
| File partial đã tồn tại | Chọn tên mới; kiểm tra thuộc đúng draft, không share tự động |
| Mất key 2-of-2 | Khôi phục backup local; không thể thay một key rồi chi tiêu UTXO cũ |
| CLI nhập sai | Đọc --help, exit code 1/2; Ctrl+C/EOF hủy code 130 |
| ACL key trên Windows | Tạo key sẽ fail nếu không thể đặt ACL; không nới toàn thư mục cho Everyone |
| RPC không phải localhost/regtest | Client từ chối; kiểm tra cookie/node config, không bypass chain check |

Nếu API read-only smoke bị lỗi mạng/TLS, đọc log validation thật; không suy ra
HTTP mock pass có nghĩa API live đã chạy. Network lỗi không ảnh hưởng offline tests.
