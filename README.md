# Lab 02 — Understanding Bitcoin’s Scripting Language

Project Python thực hành **P2PKH** và **P2SH Multisig 2-of-2**, ký ECDSA thật,
serialize giao dịch legacy và xác minh bằng interpreter `btclib`. Tài liệu tiếng Việt.
Đã đọc `Lab 02.pdf` (6 trang) và triển khai theo `LAB02_CODEX_SPEC.md`.

**Kết quả hiện tại: core offline hoạt động; giao dịch testnet công khai đang chờ
sinh viên nhận faucet và chủ động xác nhận broadcast.** Xem kết quả kiểm tra thực tế
trong [IMPLEMENTATION_STATUS](docs/IMPLEMENTATION_STATUS.md).

## Cài đặt Windows / PowerShell

Đã kiểm tra Python **3.11.6**, Windows. Không cần đổi ExecutionPolicy:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.\.venv\Scripts\python.exe main.py --help
.\.venv\Scripts\python.exe main.py --network offline demo
.\.venv\Scripts\python.exe -m pytest -q
```

Nếu thiếu `py`, dùng `python -m venv .venv` sau khi kiểm tra `python --version`.
Linux (chưa chạy trong phiên nghiệm thu này):

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/python main.py demo
.venv/bin/python -m pytest -q
```

`python-bitcoinlib==0.12.2` gặp `TypeError` khi tìm DLL OpenSSL trên máy này.
Project dùng **btclib==2026.11.14** và **ecc==2026.11.14** theo quyền thay thư viện
ở §3.1 đặc tả. Không sửa DLL hệ thống, không tắt TLS, không tự viết ECDSA/interpreter.
Dependencies và dependency gián tiếp được pin theo môi trường đã cài/chạy.

## Chạy và demo

### Giao diện ví và giao dịch trên localhost

```powershell
.\.venv\Scripts\python.exe web.py
```

Mở **http://localhost:8501** trong trình duyệt. Không cần cài thêm thư viện.
Trang chính là workspace lưu lâu dài, mặc định chọn **Testnet4** ở lần mở đầu.
Hỗ trợ tạo ví bằng tên riêng, xem public key/address/Script, tạo quỹ P2SH từ hai
public key, tra/chọn UTXO, nhập địa chỉ nhận bất kỳ, amount hoặc spend-all,
phí/change, ký P2PKH hoặc partial multisig, import/export draft/partial,
combine, verify/trace, broadcast với xác nhận tự gõ, status/explorer và evidence JSON.

Dữ liệu dùng chung với CLI ở `data/<network>/`; ví/draft/chữ ký/history không mất
khi tắt server. Chỉ nghe trên `127.0.0.1`, không hiển thị WIF/private key lên trang.
Sao lưu test key local trước funding. Giao diện không tự lấy coin từ faucet,
không tự gửi giao dịch; accepted khác confirmed. Core hỗ trợ một input confirmed.

Chọn **Offline · luyện tập** để tạo funding mô phỏng (cấm broadcast). Bài demo
cũ vẫn ở **http://localhost:8501/demo**, dùng namespace riêng trong `data/web-demo`.
Hướng dẫn thao tác đầy đủ: [WEB_DEMO](docs/WEB_DEMO.md).
Nhấn `Ctrl+C` để dừng. Nếu cổng bận, dùng `web.py --port 8502`.

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python main.py --network offline menu
& $python main.py --network offline demo
& $python main.py --network testnet4 wallet create alice
& $python main.py --network testnet4 wallet create bob
& $python main.py --network testnet4 wallet show alice
& $python main.py --network testnet4 wallet list
```

`demo` lưu hai ví `demo-alice`, `demo-bob` **chỉ trong offline**, tạo raw funding
fixture nhất quán, ký/xác minh P2PKH và multisig (B ký trước A), thử tamper output.
TXID offline có thể trông giống TXID thật nhưng **không tồn tại trên blockchain**.
Rerun giữ nguyên khóa. Demo không gọi internet, không broadcast.

Luồng đầy đủ từng Task, lệnh cho funding, draft, sign, trace, broadcast, status và
evidence: [DEMO_GUIDE](docs/DEMO_GUIDE.md). Các command đều có `--help`.
`--network` và `--data-dir` đặt **trước** subcommand.

## Mạng, phí và khóa

| Chế độ | Backend | Kết quả có thể chứng minh |
|---|---|---|
| `offline` mặc định | Raw fixture local | Chữ ký/Script và arithmetic, cấm broadcast |
| `testnet4` | HTTPS mempool.space/testnet4/api | Public testnet sau faucet/xác nhận người dùng |
| `testnet3` | HTTPS mempool.space/testnet/api | Chỉ khi giảng viên yêu cầu; storage riêng |
| `regtest` | JSON-RPC localhost, cookie, kiểm tra chain | Node integration opt-in |

Không hỗ trợ mainnet. Các mạng thử nghiệm chia sẻ địa chỉ legacy: prefix không
chứng minh blockchain. Chương trình decode checksum và script type; mạng transport
được lựa chọn độc lập. Không chuyển data giữa testnet3/testnet4.

MVP chọn **một input confirmed**, P2PKH/P2SH legacy, pubkey nén, SIGHASH_ALL.
Prevout lấy từ raw transaction và đối chiếu TXID/value/script, không tin amount tự nhập.
Không dùng trực tiếp coinbase. Tất cả tiền là integer satoshi; RPC dùng Decimal.
Fee estimate bảo thủ theo loại input, kiểm tra lại size sau ký; giới hạn 100 sat/vB,
100.000 sat fee. Change trở lại sender. Dust policy lab: P2PKH 546 sat, P2SH 540 sat
(mô hình relay 3 sat/vB), không bảo đảm policy mọi node; mặc định từ chối change dust,
`--absorb-dust` là lựa chọn chủ động hoặc dùng `--spend-all`.

Broadcast preview đầy đủ và yêu cầu gõ `TESTNET4 <12 ký tự đầu TXID>`; Enter hủy.
Service kiểm tra lại Script, fee và UTXO unspent trước POST. Timeout/mất phản hồi lưu
`UNKNOWN`, không tự POST lại; tra TXID trước. Node/API accepted chưa phải confirmed.
GET retry tối đa 3, POST không retry, không theo redirect.

Private WIF lưu plaintext **chỉ test key** dưới `data/<network>/secrets/<signer>.json`.
Không đưa WIF vào lệnh hoặc terminal. File mới trên Windows tắt ACL kế thừa, chỉ cấp
current SID và SYSTEM; Unix mode 0600. Đây không phải encryption hay ví production.
Sao lưu secret ở nơi local riêng trước funding; mất khóa có thể mất khả năng chi tiêu.
Không commit/chia sẻ `data`, `.env`, partial, raw signed draft chưa gửi.
File partial chứa chữ ký có khả năng ủy quyền chi tiêu, chỉ chuyển giữa các bên sau
khi chủ động đồng ý. Ký cùng máy mô phỏng hai vai, không tạo hai miền bảo mật.

## Thiết kế và giới hạn

```text
CLI → p2pkh / multisig → transaction / wallet / script_engine
                    ↘ service → backend offline / mempool / regtest
                              → storage riêng mạng → evidence allowlist
```

| File/thư mục | Trách nhiệm |
|---|---|
| `main.py`, `src/cli.py` | CLI, preview và xác nhận |
| `src/wallet.py`, `storage.py` | Khóa, địa chỉ, scripts, atomic JSON và private ACL |
| `src/transaction.py`, `models.py`, `config.py` | Draft ID, validation, fee/change, serialization |
| `src/p2pkh.py`, `multisig.py` | Ký, partial binding, ghép theo pubkey order |
| `src/script_engine.py` | Verifier thật và snapshots stack của interpreter |
| `src/backends/`, `service.py` | Prevouts, HTTP/RPC, broadcast safety và history |
| `src/evidence.py`, `demo.py` | Export public allowlist, demo offline |
| `tests/` | Crypto negative tests, mock API, CLI, storage và Regtest opt-in |
| `docs/` | Lý thuyết, demo, test plan, trạng thái, dàn ý báo cáo |

Trace được gắn nhãn giáo dục: snapshot thật từ btclib, không phải Bitcoin Core
consensus oracle. Verifier bật P2SH, DERSIG, NULLDUMMY, STRICTENC, LOW_S,
SIGPUSHONLY, CLEANSTACK, MINIMALDATA. Node còn kiểm tra UTXO, double-spend,
consensus/policy khác. Chưa tuyên bố đã được node chấp nhận khi Regtest chưa chạy.
Có giao diện web local cho cả workspace testnet và luyện tập offline, bên cạnh CLI.
Không hỗ trợ witness, RBF, nhiều input, ví production hoặc tự động faucet.

## Kiểm thử, báo cáo và nộp bài

```powershell
& $python -m pytest -q
& $python -m pytest -q -m 'not regtest'
& $python -m pip check
```

Unit tests chặn HTTP chưa mock. Hướng dẫn integration:
[REGTEST_GUIDE](docs/REGTEST_GUIDE.md). Kết quả, môi trường và blocker thật ở
[IMPLEMENTATION_STATUS](docs/IMPLEMENTATION_STATUS.md); ma trận test ở
[TEST_PLAN](docs/TEST_PLAN.md). Không lấy offline làm bằng chứng public testnet.

Báo cáo theo [REPORT_OUTLINE](docs/REPORT_OUTLINE.md): ≤15 trang, font 12pt,
không source code hay ảnh source. Cần thông tin nhóm và hình/TXID thật trước khi
tạo `Report.pdf` cuối. Xem [SUBMISSION_CHECKLIST](docs/SUBMISSION_CHECKLIST.md).
Hiện **NOT_READY_FOR_SUBMISSION**. Không tự gửi LMS/email.

## Nguồn thực sự sử dụng

- `Lab 02.pdf`, tr. 1–6: đề bài chính; `LAB02_CODEX_SPEC.md`: đặc tả triển khai.
- [btclib source, MIT](https://github.com/btclib-org/btclib),
  [API Script](https://btclib.readthedocs.io/en/latest/btclib.script.html): thư viện được gọi, không chép ví dụ nguyên khối.
- [python-bitcoinlib](https://github.com/petertodd/python-bitcoinlib): khảo sát tương thích, không phải dependency runtime cuối.
- [Bitcoin Transactions](https://developer.bitcoin.org/devguide/transactions.html): UTXO và transaction.
- [Mempool Testnet4 REST](https://mempool.space/testnet4/docs/api/rest): endpoint/schema.
- [BIP16](https://github.com/bitcoin/bips/blob/master/bip-0016.mediawiki): P2SH;
  [BIP147](https://github.com/bitcoin/bips/blob/master/bip-0147.mediawiki): NULLDUMMY.
- [Bitcoin Core](https://bitcoincore.org/en/download/): node tùy chọn.
- [Coinfaucet Testnet4](https://coinfaucet.eu/en/btc-testnet4/): trang đã kiểm tra khi triển khai,
  chưa nhận coin, không khẳng định đang cấp phát hoặc hỗ trợ mọi loại địa chỉ.

Project được xây dựng với hỗ trợ Codex theo yêu cầu. Sinh viên cần tự chạy, kiểm tra,
giải thích và khai báo AI theo quy định giảng viên; không tự nhận kết quả thực nghiệm
hoặc trải nghiệm cá nhân chưa thực hiện.
