# Lỗi thường gặp trên máy này

## Trạng thái ví hiện tại

Task 1 và Task 2 đã được broadcast và confirmed trên Testnet4: Task 1 ở block 164747, Task 2 ở block 164759. Evidence cuối là `task1-evidence.json` và `task2-evidence-confirmed.json`. Không cần xin faucet hoặc broadcast lại cho hai task này. Nếu muốn kiểm tra, dùng `tx status` với TXID trong [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md).

## Không chạy được Python

- Nếu CMD báo `'py' is not recognized`, máy chưa có Python Launcher. Không dùng `py -3.11`.
- Nếu `python -3.11` báo `Unknown option: -3`, lệnh `python` không phải Python Launcher.
- Project hiện dùng venv có sẵn ở `C:\CQ23\BlockChain\Lab02\.venv`, tạo từ Python Anaconda 3.12.13. Từ thư mục project, chạy trực tiếp:

  ```cmd
  ..\.venv\Scripts\python.exe --version
  ```

- Chỉ tạo lại venv nếu thư mục đó chưa tồn tại. Mở CMD trong project và chạy:

  ```cmd
  C:\Users\ACER\anaconda3\python.exe -m venv ..\.venv
  ```

## Không tìm thấy requirements.txt

Lệnh trước đó chạy từ thư mục cha. Trước hết vào đúng thư mục có `main.py`:

```cmd
cd /d C:\CQ23\BlockChain\Lab02\Lab2_blockchain
..\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
```

Các lệnh trong tài liệu đều giả sử CMD đang ở thư mục này.

## Ví hoặc giao dịch

| Tình huống | Cách xử lý |
|---|---|
| Alias Alice/Bob đã có | Dùng `wallet show alice` hoặc `wallet show bob`; không tạo lại và không xóa khóa đã nhận coin. |
| Faucet chưa gửi hoặc UTXO chưa hiện khi làm task mới | Chọn đúng Testnet4, kiểm tra địa chỉ, chờ xác nhận rồi chạy lại `utxo list`. Không tự điền UTXO giả. Hai giao dịch lab hiện tại đã confirmed, không cần faucet lại. |
| Faucet không nhận địa chỉ multisig | Nếu có Testnet coin, nạp vault bằng giao dịch Alice → vault theo đúng luồng Task 1; chờ confirmed. |
| Build báo không đủ tiền hoặc change dust | Giảm số tiền nhận, lấy fee hợp lý bằng lệnh `fees`, hoặc dùng `--spend-all`. Đọc preview trước khi ký. |
| Build báo cần chọn outpoint | Nếu ví có nhiều UTXO, truyền đúng `--outpoint TXID:VOUT` từ kết quả `utxo list`. |
| Verify thất bại sau khi đổi giao dịch | Tạo draft mới và ký lại; không sửa file draft sau khi ký. |
| Broadcast hỏi mã xác nhận | Chỉ nhập đúng mã sau khi đã đối chiếu network, địa chỉ nhận, số tiền và phí. Enter để hủy. |
| Broadcast báo UNKNOWN/timeout hoặc giao dịch còn mempool | Tra TXID bằng `tx status` và explorer; chờ trạng thái cập nhật, không gửi lại cùng draft vì mạng có thể đã nhận. Khi status là `CONFIRMED_TESTNET`, giao dịch đã có block. |
| File JSON/partial đã tồn tại | Chọn tên file mới để tránh ghi đè. Không xóa dữ liệu ví để sửa lỗi này. |
| Lỗi kết nối API Testnet | Chờ mạng/API ổn định rồi thử truy vấn lại. Demo offline không chứng minh API Testnet đang hoạt động. |

Không gửi private key/WIF, file secrets hoặc bản sao lưu khóa lên faucet, chat hay kho Git. Xem lệnh đúng cho từng task trong [DEMO_GUIDE.md](DEMO_GUIDE.md).
