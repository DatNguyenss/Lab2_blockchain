# Lab 02 — Bitcoin Script

Project Python dạng CLI để học Bitcoin Script qua **P2PKH** và **P2SH multisig 2-of-2**. Lab dùng UTXO, khóa ECDSA, chữ ký, xác minh Script và giao dịch Testnet4.

## Kết quả bạn đã thực hiện

Hai giao dịch chi tiêu chính đều đã được xác nhận trên **Testnet4**:

| Task | Giao dịch | Kết quả | Phí |
|---|---|---|---:|
| 1 — P2PKH Alice → Bob | [d23d31b86112…eddbd3b6](https://mempool.space/testnet4/tx/d23d31b86112ea5a13cd96c56d903778fbbcbe74e8162f213a537163eddbd3b6) | Bob nhận 30,000 sat; Alice nhận lại 443,121 sat tiền thừa; confirmed ở block 164747 | 227 sat |
| 2 — P2SH 2-of-2 vault → Bob | [68c4d48eb917…2956ecca](https://mempool.space/testnet4/tx/68c4d48eb91734f9514038fa2e0b0830403df6594d89983752b7edbc2956ecca) | Cần chữ ký Alice và Bob; Bob nhận 30,000 sat; vault nhận lại 249,239 sat; confirmed ở block 164759 | 684 sat |

Task 1 được nạp 473,348 sat từ funding TX `5d4793abd3c06665acb2ea44c64e22d25c9f6d8ce8c57e7625bb1c8d42aca18e` (block 164740). Vault Task 2 được nạp 279,923 sat từ TX `34c02bd3a922cd11cc74a38500c09c788ab470315d1c454078c6769a0f0a3e83` (block 164752).

Evidence JSON ở `task1-evidence.json` và `task2-evidence-confirmed.json` lưu thông tin public của giao dịch, xác minh cục bộ và trạng thái xác nhận. Git bỏ qua các file `*-evidence*.json`; giữ file ở máy hoặc đưa vào gói nộp nếu giảng viên cho phép. Không đưa ví/khóa trong `data` vào gói nộp.

## Chạy trên máy Windows này

Mở **CMD** và chạy từ thư mục project:

```cmd
cd /d C:\CQ23\BlockChain\Lab02\Lab2_blockchain
..\.venv\Scripts\python.exe --version
..\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
..\.venv\Scripts\python.exe main.py --help
```

Venv hiện nằm ở `C:\CQ23\BlockChain\Lab02\.venv` và dùng Python 3.12.13. Máy không có lệnh `py`; `python -3.11` cũng không hợp lệ với lệnh `python` đang cài. Vì vậy dùng trực tiếp `..\.venv\Scripts\python.exe` như trên. Chỉ chạy lệnh cài thư viện khi mới tạo venv hoặc thiếu thư viện. Nếu venv bị mất, xem cách tạo lại trong [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

Demo local, không cần Testnet coin và không broadcast:

```cmd
..\.venv\Scripts\python.exe main.py --network offline demo
```

Kiểm tra trạng thái một giao dịch đã làm:

```cmd
..\.venv\Scripts\python.exe main.py --network testnet4 tx status d23d31b86112ea5a13cd96c56d903778fbbcbe74e8162f213a537163eddbd3b6
..\.venv\Scripts\python.exe main.py --network testnet4 tx status 68c4d48eb91734f9514038fa2e0b0830403df6594d89983752b7edbc2956ecca
```

Để xem từng bước tạo ví, nạp coin, build, ký và xác minh, xem [DEMO_GUIDE.md](docs/DEMO_GUIDE.md). Hai giao dịch nêu trên đã broadcast và confirmed; không cần broadcast lại.

## Ba phần của Lab

1. **P2PKH:** Alice dùng chữ ký từ khóa riêng của mình để chi tiêu UTXO và gửi coin cho Bob.
2. **P2SH 2-of-2:** UTXO của vault chỉ chi tiêu được khi có đủ chữ ký từ Alice và Bob.
3. **Báo cáo:** giải thích thiết kế, cách chạy, kết quả, khó khăn và bài học theo đề.

Phần giải thích khái niệm ở [THEORY.md](docs/THEORY.md), trạng thái thực tế ở [IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md), và yêu cầu báo cáo ở [REPORT_OUTLINE.md](docs/REPORT_OUTLINE.md).

## Mạng, khóa và kiểm tra

- `offline` chỉ dùng dữ liệu cục bộ; không chứng minh giao dịch đã được mạng Bitcoin nhận.
- `testnet4` dùng REST API công khai của Mempool.space để đọc UTXO/phí/trạng thái và gửi giao dịch. Tạo ví chỉ sinh khóa local; không cần cài Bitcoin Core.
- `verify` thành công là xác minh Script cục bộ. `BROADCAST_ACCEPTED`, mempool và `CONFIRMED_TESTNET` là các trạng thái mạng khác nhau.
- Private key/WIF nằm trong dữ liệu ví local; không gửi cho faucet, chat hay kho Git. Faucet chỉ cần địa chỉ public.
- Lệnh chạy bộ test tự động (chưa chạy lại sau lần dọn project):

  ```cmd
  ..\.venv\Scripts\python.exe -m pytest -q
  ```

## Cấu trúc chính

| Đường dẫn | Vai trò |
|---|---|
| `main.py`, `src/cli.py` | Lệnh ví, giao dịch, xác minh và broadcast có xác nhận |
| `src/wallet.py`, `src/storage.py` | Khóa test, địa chỉ, redeemScript và lưu dữ liệu |
| `src/transaction.py`, `src/models.py` | UTXO, input/output, phí và tiền thừa |
| `src/p2pkh.py`, `src/multisig.py` | Ký P2PKH và ghép chữ ký multisig |
| `src/script_engine.py` | Xác minh Script và trace stack |
| `src/backends/` | Demo offline và API Testnet |
| `tests/` | Kiểm tra logic, chữ ký và CLI |
| `docs/` | Hướng dẫn, lý thuyết, trạng thái và checklist |
| `data/` | Ví, draft và dữ liệu local; không đưa khóa vào bản nộp |

## Việc còn lại để nộp

Phần thực hành Task 1 và Task 2 đã hoàn tất. Bản nộp vẫn cần Group ID/thông tin thành viên, nội dung trải nghiệm do nhóm tự viết, ảnh phù hợp và `Report.pdf` cuối. Xem [SUBMISSION_CHECKLIST.md](docs/SUBMISSION_CHECKLIST.md). Không đưa source code vào báo cáo; kiểm tra giới hạn 15 trang và cỡ chữ 12pt theo PDF đề.

## Tài liệu tham khảo

- `Lab 02.pdf` trong project.
- [btclib](https://github.com/btclib-org/btclib) và [btclib Script API](https://btclib.readthedocs.io/en/latest/btclib.script.html).
- [Bitcoin Transactions — Developer Guide](https://developer.bitcoin.org/devguide/transactions.html).
- [BIP16 — P2SH](https://github.com/bitcoin/bips/blob/master/bip-0016.mediawiki) và [BIP147 — NULLDUMMY](https://github.com/bitcoin/bips/blob/master/bip-0147.mediawiki).
