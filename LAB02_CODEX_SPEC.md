# LAB 02 — BITCOIN SCRIPT LAB

## Đặc tả triển khai và nghiệm thu dành cho Codex

**Nguồn yêu cầu:** `Lab 02.pdf` (Blockchain course | 2026, Knowledge Engineering Department, 6 trang).  
**Tên đề tài gốc:** Understanding Bitcoin’s Scripting Language.  
**Mục tiêu:** Xây dựng project Python hoàn chỉnh để tự tạo, khóa, ký, xác minh và chi tiêu UTXO bằng P2PKH và P2SH Multisig 2-of-2; có giao dịch thật trên Bitcoin testnet, kiểm thử tự động và tài liệu giúp sinh viên hiểu bản chất.  
**Môi trường mục tiêu:** Windows 10/11, PowerShell, VS Code, Python 3.11 hoặc phiên bản tương thích được kiểm chứng. Linux là môi trường phụ.  
**Ngôn ngữ:** README, hướng dẫn, thông báo giải thích và báo cáo tiếng Việt; tên hàm, biến, module bằng tiếng Anh.

---

## 0. Chỉ thị dành cho Codex

Bạn là kỹ sư Python/Bitcoin và người hướng dẫn thực hành Blockchain. Hãy đọc toàn bộ file này và `Lab 02.pdf` trước khi sửa mã. Đây là đặc tả để **triển khai project thực sự trong workspace**, không phải chỉ trả lời bằng một đoạn mã mẫu hoặc kế hoạch. Nếu PDF không có trong workspace, ghi rõ và dùng các yêu cầu đã trích tại mục 1, không suy diễn yêu cầu mới của giảng viên.

1. Kiểm tra thư mục hiện tại, `git status`, phiên bản Python, các file đã có, quy ước của repository. Không xóa hoặc ghi đè nội dung của sinh viên ngoài phạm vi cần thiết. Nếu workspace trống, tạo project theo mục 4.
2. Lập kế hoạch thực thi ngắn, sau đó triển khai theo từng milestone tại mục 16. Dùng terminal, viết file, chạy kiểm thử và sửa lỗi thực tế trong phạm vi quyền hiện có. Không dừng lại ở việc đề xuất code.
3. Ưu tiên chức năng Bitcoin chính xác, dễ đọc, dễ giải thích khi vấn đáp. Không tự xây dựng thuật toán ECDSA, thuật toán băm hoặc một Bitcoin consensus engine hoàn chỉnh. Sử dụng thư viện đã được kiểm chứng.
4. Hoàn thành CLI và toàn bộ kiểm thử bắt buộc trước. Giao diện web trực quan là phần nâng cao nên triển khai sau khi core hoạt động; nếu không khả thi, ghi rõ lý do, không hy sinh Task 1/2.
5. Tuyệt đối không dùng BTC mainnet, không mua BTC, không sử dụng ví hoặc khóa thật. Không yêu cầu sinh viên gửi private key lên chat, faucet, explorer, server bên thứ ba. Không tự động broadcast lên mạng công khai; mỗi giao dịch cần xác nhận chủ động của người dùng sau khi xem preview.
6. Không tự động vượt CAPTCHA, hạn mức faucet hoặc dùng dịch vụ trả tiền để nhận test BTC. Faucet là thao tác do sinh viên thực hiện. Không giả mạo faucet response, TXID, xác nhận block, ảnh chụp, kết quả test hay khó khăn đã gặp.
7. Mọi kết quả phải phân loại rõ: `OFFLINE_TEST`, `REGTEST`, `TESTNET4` (hoặc testnet được giảng viên chỉ định). Không dùng kết quả mô phỏng để tuyên bố đã thực hiện giao dịch công khai.
8. Nếu thiếu mạng, không có faucet BTC, chưa có Bitcoin Core hoặc không có quyền cài đặt: hoàn thành phần có thể chạy offline, ghi lại blocker và lệnh/hướng dẫn sinh viên thực hiện phần còn thiếu. Không ghi nhận một Task đã nghiệm thu nếu chưa có bằng chứng tương ứng.
9. Không nộp source code do bên khác sao chép nguyên xi. Trích dẫn thư viện, ví dụ, tài liệu được sử dụng; ghi rõ các phần sinh viên cần tự kiểm tra, thực hành, giải thích và xác nhận. Tuân thủ quy định chống đạo văn của môn học.
10. Sau khi kết thúc, cung cấp danh sách file thay đổi, lệnh khởi chạy, kết quả test đã chạy, những điểm còn thiếu, hướng dẫn demo từng Task và checklist đóng gói. Cập nhật `docs/IMPLEMENTATION_STATUS.md` dựa trên kết quả thật.

### Phạm vi ưu tiên

| Mức | Phạm vi | Điều kiện |
|---|---|---|
| P0 — yêu cầu đề | P2PKH nhận/chi tiêu test BTC; P2SH 2-of-2 nhận/chi tiêu test BTC; phân tích; tài liệu và đóng gói | Phải hoàn thành, ngoại trừ bước cần người dùng thao tác faucet/broadcast phải ghi pending nếu chưa thực hiện |
| P1 — chất lượng kỹ thuật | CLI, lưu khóa an toàn cho lab, truy vấn UTXO, phí/change, kiểm thử dương/âm, mô phỏng Stack, nhật ký, README | Mục tiêu triển khai đầy đủ |
| P2 — nâng cao | Streamlit UI, ký độc lập qua file, Regtest tích hợp, xuất bằng chứng, báo cáo mẫu | Không được ảnh hưởng P0; ưu tiên ký độc lập và Regtest trước trang trí UI |

## 1. Đối chiếu yêu cầu gốc của Lab 02

Các yêu cầu dưới đây được tổng hợp từ đề; các yêu cầu kỹ thuật chi tiết ở các mục sau là **đề xuất triển khai**, không phải mọi tính năng đều được giảng viên yêu cầu.

| Mã | Vị trí trong đề | Yêu cầu gốc | Deliverable |
|---|---|---|---|
| R01 | §1, §2 (tr. 1–2) | Hiểu Bitcoin Script, địa chỉ, giao dịch, UTXO, các opcode | README lý thuyết, demo Stack, giải thích trong báo cáo |
| R02 | §3 (tr. 2) | Ví testnet, tài liệu, môi trường lập trình, faucet | Hướng dẫn chuẩn bị và cấu hình mạng |
| R03 | §4.2–4.3 (tr. 3) | Tạo P2PKH Script cho địa chỉ | Wallet, public key hash, script ASM/hex |
| R04 | §4.3 (tr. 3) | Gửi testnet BTC tới địa chỉ P2PKH bằng faucet | Funding TXID, vout, value, UTXO thực |
| R05 | §4.3–4.4 (tr. 3–4) | Tạo input/output, ký, broadcast và chi tiêu được BTC đã khóa | Spending TXID, xác nhận và output nhận |
| R06 | §5.2–5.3 (tr. 4–5) | Tạo 2-of-2 multisig redeem script và P2SH address | Hai public key, redeem script, script hash và address |
| R07 | §5.3 (tr. 5) | Faucet gửi testnet BTC tới multisig | Funding TXID và UTXO multisig |
| R08 | §5.3–5.4 (tr. 5) | Tạo giao dịch, ký bằng hai private key, broadcast, chi tiêu thành công | Hai chữ ký, scriptSig, spending TXID |
| R09 | §6 (tr. 5–6) | Phân tích bảo mật, ứng dụng, ưu/nhược điểm Bitcoin Script và trải nghiệm | Nội dung Task 3 trong báo cáo |
| R10 | §7 (tr. 6) | Folder Group ID chứa Code và Report.pdf, nén đúng quy định | ZIP cuối cùng sau khi người dùng cung cấp thông tin |

### Các điểm cần làm rõ trong đề

- Task 1 nhắc địa chỉ testnet được cung cấp, nhưng code mẫu tự tạo private key/address. Task 2 nhắc public keys được cung cấp, nhưng code mẫu sinh hai bộ khóa. Mặc định tự sinh khóa lab; nếu giảng viên cung cấp dữ liệu riêng thì dùng dữ liệu đó theo hướng dẫn. Không thể chi tiêu UTXO của một địa chỉ chỉ bằng địa chỉ hoặc public key; cần bên giữ khóa tương ứng ký hợp lệ. Hỗ trợ nhập public key và ký ngoài mà không yêu cầu tiết lộ private key của người khác.
- Code mẫu có `create_txin`, `create_txout`, `create_signed_transaction`, `broadcast_tx` nhưng không định nghĩa. Dòng tạo signed transaction multisig trong PDF bị cắt. Tự triển khai các chức năng này bằng API thư viện phù hợp, không copy nguyên placeholder.
- Đề không chỉ định testnet thế hệ nào. Chọn Testnet4 làm mặc định kỹ thuật, có cấu hình thay thế Testnet3 nếu giảng viên yêu cầu. Signet/Regtest không mặc nhiên thay cho testnet công khai; cần ghi rõ và xin phép giảng viên nếu dùng thay thế.
- Đề giới thiệu `OP_CHECKLOCKTIMEVERIFY` nhưng không bắt buộc thực hiện timelock. Không chuyển bài lab thành smart contract Solidity, ví thương mại, hệ thống thanh toán thật hoặc full node bắt buộc.
- Cụm định dạng “single page, 12pt font” trong §7 có thể chưa rõ vì đồng thời quy định tối đa 15 trang. Báo cáo mặc định một cột, font 12pt, A4; phải đối chiếu mẫu giảng viên nếu có. Không khẳng định một cột là diễn giải chính thức.

## 2. Kiến thức nghiệp vụ phải thể hiện trong project

### 2.1 UTXO và transaction

- UTXO là một output chưa bị chi tiêu; định danh bằng cặp `(txid, vout)`. Không có thao tác trừ số dư tài khoản trực tiếp.
- Một input tham chiếu toàn bộ một UTXO. Khi chi tiêu, tạo các output mới; nếu dư thì trả về change address. Phí không phải một output gửi tới miner.
- Mọi số tiền trong core là integer satoshi. `1 BTC = 100_000_000 satoshi`. Không sử dụng float cho tiền. Nếu RPC trả BTC dạng thập phân thì parse bằng Decimal và kiểm tra chuyển đổi chính xác.
- Ví dụ minh họa: input 100.000 sat, gửi 60.000 sat, change 39.000 sat, fee 1.000 sat. Đây là ví dụ giả định, không phải kết quả thực nghiệm.
- Phân biệt TXID, raw transaction hex, vout, scriptPubKey, scriptSig, redeemScript, signature hash và digital signature.
- Một giao dịch có Script hợp lệ vẫn có thể bị node từ chối vì UTXO không tồn tại, đã chi tiêu, output không hợp lệ, phí/policy, hoặc các quy tắc khác.
- Broadcast accepted không đồng nghĩa confirmed. Phân biệt trạng thái local verified, mempool accepted, confirmed và unknown/rejected.

### 2.2 Khóa và địa chỉ

- Sinh private key bằng CSPRNG thông qua API thư viện và xác nhận scalar hợp lệ secp256k1; ưu tiên public key nén 33 byte. Xử lý trường hợp hiếm scalar không hợp lệ bằng sinh lại.
- Public key = khóa công khai dẫn xuất từ private key; HASH160 = RIPEMD160(SHA256(data)).
- P2PKH address mã hóa version + HASH160(public key) + checksum Base58Check. P2SH address mã hóa version + HASH160(redeemScript) + checksum.
- Địa chỉ legacy testnet P2PKH thường bắt đầu `m`/`n`; P2SH thường bắt đầu `2`. Không dùng prefix như phương thức xác thực duy nhất; phải decode, kiểm tra checksum và loại script.
- Testnet3, Testnet4 và Signet chia sẻ nhiều tham số định dạng địa chỉ legacy; không suy ra mạng blockchain từ prefix. Phải tách `address_encoding` khỏi network transport/backend.
- Private key dùng để ký, public key để kiểm tra. Không truyền WIF/private scalar đến bên ngoài. WIF là một biểu diễn khóa bí mật, không phải public key.

### 2.3 Bitcoin Script chính xác

| Opcode | Hành vi cần minh họa |
|---|---|
| OP_DUP | Sao chép phần tử đỉnh stack |
| OP_HASH160 | Băm phần tử đỉnh bằng SHA256 rồi RIPEMD160 |
| OP_EQUAL | So sánh hai phần tử, đẩy boolean |
| OP_EQUALVERIFY | So sánh và thất bại nếu không bằng nhau |
| OP_CHECKSIG | Kiểm tra chữ ký trên sighash với public key và đẩy boolean; kết quả false có thể dẫn tới script thất bại |
| OP_0 | Đẩy byte vector rỗng (giá trị false/0) |
| OP_2 | Đẩy số 2 |
| OP_CHECKMULTISIG | Kiểm tra các chữ ký theo các khóa, tiêu thụ thêm dummy item do hành vi lịch sử |
| OP_CHECKLOCKTIMEVERIFY | Chỉ giải thích lý thuyết; không bắt buộc triển khai |

Script là ngôn ngữ dựa trên stack, không Turing-complete, không có vòng lặp tùy ý. Không mô tả Bitcoin Script như một môi trường DApp có trạng thái và vòng lặp giống Ethereum.

## 3. Công nghệ và chính sách tương thích

### 3.1 Stack mặc định

| Thành phần | Công nghệ |
|---|---|
| Core | Python 3.11, type hints, dataclasses, pathlib |
| Bitcoin serialization/signing | `python-bitcoinlib` (gói pip đúng tên; import `bitcoin`) |
| API công khai | `requests`, Mempool.space Testnet4 REST API |
| CLI | `argparse` + `rich` (rich có thể bỏ nếu môi trường hạn chế) |
| Cấu hình | `python-dotenv` hoặc cấu hình environment chuẩn |
| Kiểm thử | `pytest`, mock HTTP bằng fixture/monkeypatch hoặc `responses` |
| Node cục bộ tùy chọn | Bitcoin Core Regtest, JSON-RPC chỉ localhost |
| UI nâng cao | Streamlit, dùng cùng core và không công khai internet |
| Lưu trữ | JSON có schema version; không cần PostgreSQL/MySQL |

- Kiểm tra phiên bản dependency thực sự cài được, pin các phiên bản đã chạy thành công trong `requirements.txt`; không đoán version hoặc ghi "tested" nếu chưa chạy. Có thể tách `requirements-dev.txt` và `requirements-ui.txt`.
- Tránh cài nhầm package `bitcoin` thay cho `python-bitcoinlib`. Nếu Windows gặp OpenSSL/libcrypto không tương thích, ghi lỗi thật, tìm bản Python/thư viện phù hợp; nếu cần WSL, cung cấp phương án hướng dẫn. Không vô hiệu hóa bảo mật hệ thống hoặc TLS để sửa lỗi.
- `SelectParams('testnet')` dùng để tạo định dạng địa chỉ legacy tương thích testnet; nó không thiết lập kết nối Testnet4. Tất cả API/RPC phải được cấu hình theo mạng riêng, không tự động dùng mainnet.
- Nếu thư viện không tương thích môi trường, được phép thay bằng thư viện Bitcoin duy trì tốt khác sau khi ghi rõ lý do, xác minh hỗ trợ P2PKH/P2SH legacy, ký và test. Giữ nguyên giao diện core và yêu cầu nghiệp vụ.
- `VerifyScript` của python-bitcoinlib chỉ là một bước xác minh cục bộ, không được coi là consensus oracle. Một số verification flags có thể chưa được thư viện triển khai đầy đủ; không tuyên bố đã kiểm tra rule chưa hỗ trợ. Dùng Bitcoin Core `testmempoolaccept` trên Regtest hoặc node đúng mạng (nếu có) để bổ sung.

### 3.2 Các chế độ chạy

| Mode | Mục đích | Broadcast |
|---|---|---|
| offline | Fixture giao dịch giả lập, kiểm thử chữ ký và serialization | Cấm |
| regtest | Blockchain cục bộ có node thực; kiểm thử integration | Chỉ node localhost, chain phải là regtest |
| testnet4 | Hoàn thành yêu cầu faucet, giao dịch công khai | Chỉ sau xác nhận thủ công |
| testnet3 | Tùy chọn nếu được yêu cầu | Cùng nguyên tắc xác nhận; không lẫn dữ liệu testnet4 |

Mặc định `offline` khi cài mới; hướng dẫn demo công khai chọn `testnet4` rõ ràng. Không hỗ trợ mainnet. Mọi command hiển thị mode/network ở đầu output. Lưu riêng dữ liệu theo mode và mạng. Không đọc nhầm funding transaction của mạng khác.

## 4. Kiến trúc và cấu trúc thư mục

```mermaid
flowchart TD
    U[Người dùng] --> CLI[CLI / Streamlit tùy chọn]
    CLI --> P[P2PKH service]
    CLI --> M[Multisig service]
    P --> C[Core: key, UTXO, tx, script, sign, verify]
    M --> C
    C --> A[Backend interface]
    A --> O[Offline fixtures]
    A --> R[Regtest RPC]
    A --> T[Testnet4 REST]
    P --> S[Local state and evidence]
    M --> S
    C --> V[Educational stack trace]
```

Đề xuất cấu trúc dưới đây; có thể điều chỉnh theo repo hiện có nhưng không bỏ trách nhiệm module.

```text
BitcoinScriptLab/
├── main.py                       # CLI entrypoint
├── app.py                        # Streamlit, nếu triển khai
├── README.md
├── requirements.txt
├── requirements-dev.txt
├── requirements-ui.txt           # tùy chọn
├── .env.example
├── .gitignore
├── pyproject.toml                # pytest/lint config, nếu cần
├── src/
│   ├── __init__.py
│   ├── config.py                 # network/mode, timeout, paths, safety checks
│   ├── models.py                 # UTXO, draft, signature, tx status, errors
│   ├── wallet.py                 # key/address creation, import public keys
│   ├── storage.py                # JSON atomic writes, private store, schema
│   ├── transaction.py            # build, validate, fee/change, serialize
│   ├── script_engine.py          # script verify + educational stack trace
│   ├── p2pkh.py                  # P2PKH workflow
│   ├── multisig.py               # P2SH 2-of-2 workflow and separate signers
│   ├── evidence.py               # sanitized export
│   ├── cli.py
│   └── backends/
│       ├── __init__.py
│       ├── base.py               # backend protocol
│       ├── offline.py
│       ├── mempool.py
│       └── regtest.py            # nếu triển khai
├── tests/
│   ├── conftest.py
│   ├── test_wallet.py
│   ├── test_p2pkh.py
│   ├── test_multisig.py
│   ├── test_transaction.py
│   ├── test_api.py
│   ├── test_storage.py
│   ├── test_cli.py
│   ├── fixtures/                 # chỉ dữ liệu giả lập/test key không có giá trị
│   └── integration/              # regtest riêng, opt-in
├── scripts/
│   ├── setup.ps1                 # tùy chọn, không đổi policy hệ thống
│   └── regtest_demo.py           # nếu triển khai
├── data/
│   └── .gitkeep                  # runtime data không commit
├── docs/
│   ├── THEORY.md
│   ├── DEMO_GUIDE.md
│   ├── TEST_PLAN.md
│   ├── IMPLEMENTATION_STATUS.md
│   ├── REPORT_OUTLINE.md
│   ├── TROUBLESHOOTING.md
│   └── screenshots/             # ảnh thật do sinh viên lưu
└── logs/                         # sanitized, không commit mặc định
```

### Hợp đồng trách nhiệm

- CLI/UI: nhập liệu, xác nhận, gọi service, hiển thị output. Không chứa logic mật mã riêng.
- `wallet`: tạo/load key theo alias, tạo/import public key, validate key/address, không gọi HTTP.
- `transaction`: tạo unsigned transaction, kiểm tra input/output, tính fee, tạo change, serialize, decode, tính TXID.
- `p2pkh` và `multisig`: xây dựng script đúng chuẩn, ký từng input, verify, chuẩn bị transaction để broadcast.
- `script_engine`: gọi verifier thật, tạo trace giáo dục với dữ liệu thực nếu có thể. Không tự đánh giá PASS dựa trên trace minh họa.
- `backends`: abstraction để test offline không gọi internet. `mempool` xử lý HTTP; `regtest` xử lý RPC. `offline` dùng fixture, không tạo giao dịch public giả.
- `storage/evidence`: quản lý dữ liệu local, xuất public evidence và tuyệt đối không trộn secret store.

## 5. Thiết kế dữ liệu và quản lý khóa

### 5.1 Model tối thiểu

| Model | Các trường cần có |
|---|---|
| WalletPublic | wallet_id/alias, network, public_key_hex, address, script_pubkey_hex, created_at |
| MultisigPublic | multisig_id, network, ordered_public_keys[2], redeem_script_hex, script_hash_hex, address, script_pubkey_hex |
| UTXO | network, txid, vout, value_sat, script_pubkey_hex, confirmed, block_height tùy chọn |
| TxOutputSpec | address, value_sat, script_pubkey_hex, is_change |
| TxDraft | schema_version, network, draft_id, script_type, prevouts, unsigned_tx_hex, outputs, fee_sat, fee_rate_target, sighash_type, redeem_script_hex nếu có |
| PartialSignature | schema_version, network, draft_id, input_index, pubkey_hex, signature_hex (kèm sighash byte), sighash_hex |
| SignedTransaction | draft_id, raw_tx_hex, txid, fee_sat, size_bytes, vsize, verification result |
| TransactionRecord | mode, network, purpose, funding_outpoints, txid, fee_sat, status, explorer_url nếu có, timestamp |
| VerificationResult | ok, stage, error_code, human_message, verifier_name, checks |

- Model kiểm tra số lượng trường, kiểu, bounds, hex hợp lệ, schema version và danh sách rỗng. Reject `bool` khi yêu cầu integer satoshi nếu parser cho phép bool là int.
- Dữ liệu UTXO phải có scriptPubKey lấy từ **output thực tế** của giao dịch trước hoặc fixture/regtest backend, không chỉ tái tạo từ địa chỉ rồi giả định đúng.
- Định danh draft bất biến: hash của encoding chuẩn hóa gồm network, unsigned tx bytes, metadata prevouts (txid/vout/value/script), redeemScript và sighash type. Không coi draft_id là chữ ký hay bằng chứng ủy quyền. Kiểm tra lại khi import.
- Lưu timestamp ISO 8601 có timezone. TXID trong UI dạng hex hiển thị thông thường; chuyển byte order bằng API thư viện (`lx`/`b2lx` phù hợp), tránh đảo byte hai lần.

### 5.2 Storage và an toàn

```text
data/<mode-or-network>/
  public/wallets.json
  public/multisigs.json
  drafts/<draft_id>.json
  signatures/<draft_id>/...json
  transactions.json
  secrets/                        # private WIF/keys; local only, gitignored
```

- Mỗi lần tạo wallet yêu cầu alias duy nhất; không tái sinh hoặc ghi đè key đã funded. Có lệnh list, show public info. Có cảnh báo sao lưu khóa test cục bộ trước khi nhận BTC.
- Không lưu khóa vào `transactions.json`, draft, partial signature file, exception message, terminal log, screenshot, report hoặc export. Không in private key mặc định, không yêu cầu chức năng hiển thị private key để demo.
- Nếu dùng file WIF plaintext cho lab: ghi rõ là chỉ dùng test key, hạn chế quyền file theo hệ điều hành và lưu ngoài dữ liệu được đóng gói; không tuyên bố mã hóa nếu chưa có mã hóa. Ưu tiên file được bảo vệ cục bộ; không tự phát minh encryption.
- Tách store Alice/Bob theo signer. Một máy chạy demo chỉ mô phỏng hai bên; không được tuyên bố là hai máy hoặc hai miền bảo mật độc lập. Hỗ trợ ký riêng qua file mà signer không cần biết khóa của bên kia.
- `.gitignore` tối thiểu: `.env`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `data/**` (trừ `.gitkeep`), `logs/`, các file secret, private backups, build output. Không ignore file fixture công khai bắt buộc để test.
- JSON ghi atomic qua temp file và replace, tránh corrupt nếu chương trình bị dừng. Không âm thầm reset state lỗi. Kiểm tra path traversal từ alias/import filename.

## 6. Backend, API và nguồn UTXO

### 6.1 Backend interface

Các tên dưới đây là đề xuất; phải triển khai đầy đủ hoặc tương đương:

```python
class BitcoinBackend(Protocol):
    def get_utxos(self, address: str) -> list[UTXO]: ...
    def get_transaction(self, txid: str) -> dict: ...
    def get_transaction_hex(self, txid: str) -> str: ...
    def get_status(self, txid: str) -> TxStatus: ...
    def get_fee_rate(self) -> int: ...
    def broadcast(self, raw_tx_hex: str) -> str: ...
```

Nếu backend không có khả năng nào (ví dụ offline broadcast, API không có preflight consensus), trả lỗi rõ ràng `UnsupportedOperation`, không giả vờ hỗ trợ. Offline chỉ sử dụng fixture và không phát sinh HTTP.

### 6.2 Testnet4 REST API

Base URL: `https://mempool.space/testnet4/api`  
Explorer: `https://mempool.space/testnet4/tx/<txid>`  
Testnet3 nếu được bật riêng: `https://mempool.space/testnet/api`.

| HTTP | Path | Mục đích |
|---|---|---|
| GET | `/address/{address}/utxo` | Lấy danh sách outpoint/value/status |
| GET | `/tx/{txid}` | Đọc output thật và scriptpubkey |
| GET | `/tx/{txid}/hex` | Đọc raw transaction trước nếu cần kiểm chứng |
| GET | `/tx/{txid}/status` | Trạng thái xác nhận |
| GET | `/v1/fees/recommended` | Fee estimate (sat/vB) |
| POST | `/tx` | Gửi raw transaction hex dạng text/plain; response TXID |

Yêu cầu API client:

- Validate URL theo network allowlist, HTTPS, timeout connect/read (ví dụ 5/20 giây), TLS verification mặc định; không disable verify. Không chuyển hướng POST sang host không tin cậy.
- Xử lý timeout, 404, 429, 5xx, JSON sai schema, txid không hợp lệ, response body bất thường. Retry có giới hạn với GET và backoff; không tự POST lại khi kết quả chưa rõ. Sau timeout POST, tra cứu TXID tính cục bộ trước khi cân nhắc gửi lại với xác nhận.
- Kiểm tra scriptPubKey và value từ prevout khớp metadata UTXO, output index tồn tại. Nếu lấy raw previous tx, deserialize và đối chiếu TXID. Kiểm tra lại UTXO còn unspent trước khi broadcast; hiểu rằng vẫn có race.
- Mặc định chọn UTXO đã xác nhận. Nếu cho phép unconfirmed, cần option rõ ràng, cảnh báo và kiểm thử. Không dùng coinbase chưa mature.
- Không gửi key, signature hash bí mật hóa sai nghĩa, hoặc dữ liệu lưu trữ private lên API. API chỉ nhận địa chỉ công khai/txid và raw transaction được xác nhận gửi.
- Hiển thị link explorer đúng mạng, không tạo link Regtest giả.

### 6.3 Faucet và funding

- README giải thích cách tìm faucet Testnet4, kiểm tra đúng mạng và nhập **địa chỉ công khai**. Codex kiểm tra nguồn faucet hiện hành nếu có internet, không khẳng định đang cấp phát nếu chưa nhận BTC.
- Task 1: ưu tiên faucet gửi vào P2PKH Alice. Task 2: ưu tiên faucet gửi thẳng vào P2SH multisig như đề yêu cầu. Nếu faucet không chấp nhận địa chỉ P2SH, dùng test BTC nhận từ faucet vào ví lab rồi tạo giao dịch funding tới P2SH, ghi rõ đường đi và hỏi giảng viên nếu việc gửi trực tiếp là điều kiện bắt buộc.
- Có thể tận dụng UTXO của Bob sau Task 1 để funding Task 2 nhằm tiết kiệm test BTC; lưu bằng chứng funding thật và không dùng lại một outpoint đã spent.
- Khi faucet không khả dụng, tiếp tục offline/regtest; trạng thái public testnet là `PENDING_FUNDING`. Không mua test BTC, không spam faucet, không giả TXID.

## 7. Transaction builder — yêu cầu dùng chung

### 7.1 Luồng chuẩn

1. Chọn network, sender và recipient (chỉ địa chỉ được hỗ trợ; P2PKH/P2SH legacy là đủ).
2. Lấy UTXO và prevout thực tế. Cho phép chỉ định `txid:vout` để demo dễ tái lập. MVP có thể giới hạn một input; nếu hỗ trợ nhiều input, ký và verify từng input, không chỉ input 0.
3. Validate destination, change address, amount_sat, fee_rate; reject outpoint trùng, value <= 0, vượt MAX_MONEY, network khác, khóa không khớp script, output dust theo policy đang sử dụng.
4. Chọn fee/change strategy, build unsigned transaction. Giữ input/output order cố định trong suốt ký.
5. Hiển thị preview: input(s), output(s), số tiền, change, fee, fee rate ước tính, network, outpoint, script type, draft ID.
6. Ký bằng `SIGHASH_ALL` legacy, sau đó dựng scriptSig theo Task tương ứng. Không đổi outputs hoặc fee sau khi ký mà không tạo draft mới và ký lại.
7. Serialize, compute txid, tính size/vsize thực tế. Với các giao dịch legacy không witness, size bytes bằng vsize. Xác minh fee rate thực tế và script từng input.
8. Lưu signed draft local, không broadcast tự động. Recheck prevout/unspent, yêu cầu người dùng xác nhận network + fee + amount + recipient + txid.
9. Broadcast nếu người dùng đồng ý. Đối chiếu TXID API trả với TXID local; ghi status `BROADCAST_ACCEPTED` hoặc `UNKNOWN`/`REJECTED`. Tra cứu lại trước khi thử gửi lại.
10. Kiểm tra xác nhận qua backend; không dùng vòng chờ vô hạn. Lưu status cùng thời điểm kiểm tra, cho phép refresh vì reorg có thể làm thay đổi xác nhận.

### 7.2 Fee và change

- `fee_sat = sum(input values) - sum(output values)`; `fee_rate_actual = fee_sat / vsize`.
- Ước tính kích thước theo script type, số input/output, pubkey nén, giới hạn độ dài DER signature và CompactSize; không áp dụng chung 148 byte/input cho multisig. Chọn conservative estimate; sau khi ký kiểm tra actual vsize.
- `fee_target = ceil(target_sat_per_vbyte * estimated_vsize)`. Fee rate dương, có giới hạn cấu hình. Nếu actual fee rate không đạt mục tiêu hoặc phí vượt max, từ chối finalize/broadcast; điều chỉnh draft rồi ký lại toàn bộ.
- Khi change >= dust threshold theo loại output và policy, tạo change output về địa chỉ được kiểm soát; khi change nhỏ hơn dust, có thể cộng vào phí **chỉ nếu** trong max fee và người dùng chấp nhận, hiển thị rõ. Không dùng một ngưỡng dust tuyệt đối cho mọi script type. Nếu không đủ tiền, trả lỗi thay vì tạo negative change.
- Hỗ trợ `spend-all`: gửi tổng input trừ fee, không change; không lẫn với gửi số tiền cố định.
- Cấu hình max fee sat và max fee rate hợp lý cho lab, không tự nới khi API khuyến nghị cao. Hiển thị cảnh báo fee chiếm tỷ lệ lớn của UTXO. Không mất toàn bộ change vì bỏ quên output.
- Với nhiều input, tổng input phải tính từ prevout đúng; tuyệt đối không tin số tiền nhập tay thay cho dữ liệu backend khi public broadcast.

### 7.3 Mapping mã mẫu sang API thực tế

| Placeholder đề bài | API triển khai tham khảo |
|---|---|
| create_txin | `COutPoint`, `CMutableTxIn`, `lx(txid)` |
| create_txout | `CMutableTxOut`, `CBitcoinAddress(...).to_scriptPubKey()` sau validate |
| create_signed_transaction | `CMutableTransaction`, `SignatureHash`, `CBitcoinSecret.sign`, `CScript` |
| Verify | `VerifyScript` với flags thư viện hỗ trợ; P2SH flag bắt buộc cho multisig |
| broadcast_tx | Backend `broadcast` bằng REST/RPC |

Không copy ví dụ brainwallet/hard-coded private key trên internet vào luồng chạy thực. Chỉ dùng deterministic fixture keys trong test cô lập, không funding trên mạng công khai.

## 8. Task 1 — P2PKH: đặc tả chi tiết

### 8.1 Mục tiêu nghiệm thu

Một UTXO testnet được khóa theo P2PKH của Alice, sau đó được chi tiêu bằng giao dịch do chương trình tự tạo và ký bằng khóa Alice. Bob nhận output mới. Chương trình phải chứng minh khóa/chữ ký sai không thỏa mãn Script.

### 8.2 Công thức và cấu trúc

```text
pubkey_hash = HASH160(alice_public_key)
scriptPubKey = OP_DUP OP_HASH160 <pubkey_hash> OP_EQUALVERIFY OP_CHECKSIG
scriptSig    = <DER_signature || SIGHASH_ALL_byte> <alice_public_key>
```

- `scriptPubKey` P2PKH chuẩn có 25 byte; kiểm tra cấu trúc hex `76a914<20-byte hash>88ac`.
- Dùng khóa nén mặc định. Sighash legacy của input P2PKH được tính từ giao dịch và `scriptPubKey` của prevout thực tế, `SIGHASH_ALL`.
- `SignatureHash(prevout_script, tx, input_index, SIGHASH_ALL)` rồi ký bằng private key; append byte sighash một lần duy nhất nếu API trả DER thuần. Dùng chữ ký canonical DER/low-S theo khả năng thư viện; kiểm tra thực tế.
- `VerifyScript(scriptSig, actual_prevout_script, tx, input_index, flags=...)`. Bắt exception và ánh xạ sang kết quả rõ ràng, không coi verifier trả `None` là false. Đọc tài liệu của phiên bản đã cài để dùng flags đúng.

### 8.3 Luồng người dùng

```mermaid
flowchart TD
    A[Tạo hoặc load Alice và Bob] --> B[Hiển thị địa chỉ Alice và locking script]
    B --> C[Người dùng nhận BTC từ faucet]
    C --> D[Fetch UTXO và xác minh prevout]
    D --> E[Tạo unsigned tx gửi Bob và change]
    E --> F[Alice ký từng input]
    F --> G[VerifyScript cục bộ]
    G -->|Fail| X[Dừng và giải thích lỗi]
    G -->|Pass| H[Preview signed tx và fee]
    H --> I{Người dùng xác nhận?}
    I -->|Không| Y[Lưu draft, không gửi]
    I -->|Có| J[Broadcast đúng mạng]
    J --> K[Tra cứu TXID và output Bob]
```

### 8.4 Chức năng cần triển khai

| ID | Chức năng | Output cần hiển thị |
|---|---|---|
| P01 | Tạo/load wallet Alice, Bob | Alias, public key hex, PKH, address, network; không hiện secret |
| P02 | Tạo locking script | ASM, hex, số byte, giải thích opcode |
| P03 | Lấy funding/UTXO | TXID, vout, satoshi, scriptPubKey, confirmations/status |
| P04 | Tạo unsigned tx | Input/output, change, fee dự kiến, unsigned hex, draft ID |
| P05 | Ký | Input index, sighash, signature hex, scriptSig, raw signed hex, TXID |
| P06 | Verify | Kết quả thật, lỗi ở hash mismatch/signature/prevout nếu xác định được |
| P07 | Trace Stack | Từng bước mục 10, nêu rõ trace giáo dục |
| P08 | Broadcast | Người dùng xác nhận; TXID, trạng thái và link explorer |
| P09 | Check Bob | Output index/value/script của Bob trong giao dịch chi tiêu, UTXO nếu còn unspent |
| P10 | Negative demo | Wrong key, wrong signature, tampered output; không broadcast |

### 8.5 Bằng chứng thực nghiệm tối thiểu

- Địa chỉ Alice và scriptPubKey; không có WIF.
- Funding TXID/vout và số satoshi thực tế. Lưu trạng thái xác nhận.
- Raw spending tx, local TXID, số tiền gửi/change/phí, kết quả xác minh local.
- Spending TXID khớp API, link Explorer đúng mạng; khi đã xác nhận thì ghi block/confirmation thật.
- Bob có output đúng giá trị và script trong spending transaction. Nếu Bob đã dùng output thì không tuyên bố vẫn là UTXO.
- Test sai public key, sai chữ ký, sửa output sau ký: FAIL như kỳ vọng.

Nếu chỉ chạy offline, đánh dấu Task 1 `CORE_COMPLETE / PUBLIC_TESTNET_PENDING` chứ không đánh dấu hoàn thành toàn bộ yêu cầu.

## 9. Task 2 — P2SH Multisig 2-of-2: đặc tả chi tiết

### 9.1 Mục tiêu nghiệm thu

Tạo địa chỉ P2SH có điều kiện 2-of-2. Hai public key khác nhau, hai chữ ký tương ứng cùng một giao dịch. Chỉ một chữ ký không đủ; cả hai đúng thì Script thỏa mãn. Một UTXO multisig thật trên testnet được chi tiêu và xác minh bằng node/mạng công khai.

### 9.2 Cấu trúc script chuẩn

```text
redeemScript = OP_2 <pubkey_A> <pubkey_B> OP_2 OP_CHECKMULTISIG
script_hash  = HASH160(redeemScript)
scriptPubKey = OP_HASH160 <script_hash> OP_EQUAL
scriptSig    = OP_0 <signature_A_with_type> <signature_B_with_type> <redeemScript_bytes>
```

- Hai public key hợp lệ và khác nhau; dùng thứ tự A, B cố định trong metadata. Nếu chọn quy tắc sort public key, ghi rõ và sắp xếp chữ ký theo thứ tự thực tế sau sort. Không thay đổi thứ tự sau khi đã tạo địa chỉ funding.
- Redeem script với 2 public key nén có 71 byte; scriptPubKey P2SH chuẩn có 23 byte, hex `a914<20-byte hash>87`.
- Đưa redeemScript vào scriptSig như **một push bytes**, không nối thẳng chuỗi opcode để thực thi nhầm.
- `OP_0` là dummy rỗng do hành vi lịch sử của CHECKMULTISIG. Kiểm tra NULLDUMMY theo consensus/policy của node; nếu thư viện không hỗ trợ flag tương ứng, ghi rõ và dùng Regtest testmempoolaccept để chứng minh.
- Sighash legacy của input multisig phải dùng **redeemScript**, không dùng P2SH scriptPubKey thay cho nó. Kiểm tra HASH160(redeemScript) khớp actual prevout.
- Khi gọi VerifyScript cần bật xác minh P2SH; chỉ kiểm tra hash của redeemScript mà không thực thi redeemScript là sai nghiêm trọng.

### 9.3 Ký độc lập (ưu tiên nâng cao có ý nghĩa nghiệp vụ)

```mermaid
sequenceDiagram
    participant C as Coordinator
    participant A as Alice signer
    participant B as Bob signer
    participant N as Bitcoin backend
    C->>A: Unsigned draft + prevouts + redeemScript
    C->>B: Cùng unsigned draft + prevouts + redeemScript
    A->>A: Kiểm tra amount, fee, recipient; ký bằng key A
    A-->>C: Partial signature A
    B->>B: Kiểm tra amount, fee, recipient; ký bằng key B
    B-->>C: Partial signature B
    C->>C: Validate draft binding và order; assemble; VerifyScript
    C->>N: Broadcast sau xác nhận người dùng
    N-->>C: TXID hoặc reject reason
```

- Coordinator chỉ cần public key để tạo multisig address/draft. Có thể chạy demo Alice/Bob trên một máy nhưng tách alias/store và thao tác ký.
- Export unsigned draft JSON không chứa private key; signer import draft, validate schema, network, unsigned tx thực tế, redeemScript, membership public key, fee/value metadata, recipient và change. Public testnet signer nên đối chiếu prevouts qua backend trước khi đồng ý ký.
- Mỗi signer ký mọi input thuộc multisig mà họ được yêu cầu; output partial signature có draft ID, input index, public key, chữ ký và sighash type.
- Coordinator import partial signatures, kiểm tra đúng draft, đúng input, đúng pubkey, không trùng signer; xác minh chữ ký cryptographically trước khi assemble. Không chỉ đếm số file chữ ký.
- Có thể ký theo thứ tự B trước A; khi combine phải đặt chữ ký theo thứ tự public key trong redeemScript. Nếu người dùng thay đổi output, phải tạo draft mới và cả hai ký lại.
- Thiếu chữ ký thì finalize/broadcast phải bị chặn; negative demo có thể dựng scriptSig thiếu chữ ký để verifier thực sự từ chối.
- Không yêu cầu private key của hai người cùng gửi vào một hàm/UI nhập khóa tập trung. Nếu dùng shortcut chạy demo tự động, nó phải gọi hai signer cục bộ riêng biệt, và ghi rõ tính mô phỏng.

### 9.4 Chức năng cần triển khai

| ID | Chức năng | Output |
|---|---|---|
| M01 | Tạo/load A/B, nhập pubkey nếu cần | 2 public key khác nhau |
| M02 | Create multisig 2-of-2 | Redeem script ASM/hex, script hash, P2SH address, scriptPubKey |
| M03 | Funding / fetch UTXO | Funding outpoint/value/script đúng P2SH |
| M04 | Tạo unsigned draft | Inputs, outputs, fee, draft ID, sighash type |
| M05 | Sign Alice | Partial signature A, tiến độ 1/2 |
| M06 | Sign Bob | Partial signature B, tiến độ 2/2 |
| M07 | Combine | scriptSig đúng order, dummy rỗng, raw transaction, txid |
| M08 | Verify | P2SH hash check và redeemScript check, kết quả verifier thật |
| M09 | Negative demo | Thiếu chữ ký, chữ ký giả, duplicate signer, wrong redeemScript |
| M10 | Broadcast/status | TXID và trạng thái thực tế; output người nhận |

### 9.5 Bằng chứng nghiệm thu

- Hai public key, redeemScript, P2SH address, actual locking script.
- Funding transaction và output chứa BTC multisig.
- Ảnh hoặc log khi Alice ký: chỉ 1/2; finalize bị chặn; verifier từ chối incomplete script nếu test.
- Khi Bob ký và combine: đủ 2/2, VerifyScript thành công với P2SH flag.
- Public spending TXID và Explorer; số tiền, change, phí, trạng thái xác nhận thật.
- Không tái sử dụng cùng funding outpoint của Task 1 nếu đã spent. Nếu Task 2 nhận tiền từ output Bob, ghi rõ giao dịch funding trung gian hoặc Task 1 output gửi thẳng multisig (chỉ nếu vẫn chứng minh đầy đủ từng yêu cầu).

## 10. Script Stack visualizer — chức năng giáo dục

### 10.1 Quy tắc thiết kế

- Hiển thị stack từ đáy đến đỉnh, ghi rõ top. Mỗi step có phase, opcode, stack_before, stack_after, description, check_result và error nếu có.
- Không trình bày trace giả như kết quả interpreter thật. Nếu trace tự xây dựng cho một số opcode, đặt nhãn `Educational trace (không phải Bitcoin consensus engine)`.
- Dữ liệu hash thực khi có, chữ ký/public key có thể rút gọn trên UI nhưng cho xem full hex. Không bao giờ đưa private key lên stack.
- Nếu chữ ký/hashes được kiểm tra bằng dữ liệu thật, dùng phép băm và API verify của thư viện. PASS cuối cùng lấy từ VerifyScript thực, không lấy từ một boolean người dùng tick.
- Khi thất bại phải dừng trace tại điều kiện sai nếu biết chính xác. Nếu verifier không trả opcode cụ thể, ghi "verification failed; exact opcode unavailable", không đoán.

### 10.2 Trace Task 1 (stack đáy → đỉnh)

| Bước | Opcode | Stack sau bước (ký hiệu) |
|---|---|---|
| 1 | PUSH signature | `[sigA]` |
| 2 | PUSH pubkey | `[sigA, pubA]` |
| 3 | OP_DUP | `[sigA, pubA, pubA]` |
| 4 | OP_HASH160 | `[sigA, pubA, HASH160(pubA)]` |
| 5 | PUSH expected PKH | `[sigA, pubA, actual_hash, expected_hash]` |
| 6 | OP_EQUALVERIFY | `[sigA, pubA]` nếu hai hash bằng nhau; nếu không dừng |
| 7 | OP_CHECKSIG | `[true]` nếu chữ ký hợp lệ; `[false]` nếu không hợp lệ thông thường |

### 10.3 Trace Task 2

1. Thực thi push-only scriptSig: stack `[dummy, sigA, sigB, redeemScript]`; lưu bản sao stack phục vụ bước P2SH.
2. Thực thi scriptPubKey: HASH160(redeemScript), push expected script hash, OP_EQUAL. Kết quả hash phải true.
3. Khôi phục stack sau scriptSig, lấy redeemScript ra khỏi stack; còn `[dummy, sigA, sigB]`.
4. Thực thi redeemScript: push 2, pubA, pubB, 2; stack minh họa `[dummy, sigA, sigB, 2, pubA, pubB, 2]`.
5. OP_CHECKMULTISIG kiểm tra các chữ ký và các khóa theo thứ tự, tiêu thụ dummy; kết quả true nếu đủ điều kiện. Có thể fail trước khi push boolean nếu thiếu stack items hoặc vi phạm rule.
6. Hiển thị kết quả VerifyScript thực và giải thích việc phải chạy cả hai phase P2SH.

### 10.4 UI của trace

CLI có bảng step-by-step. UI tùy chọn có nút Previous/Next/Reset, lựa chọn happy path/wrong key/missing signature. Mọi scenario mô phỏng phải có badge `OFFLINE/DEMO` riêng, không lẫn với actual testnet.

## 11. CLI và trải nghiệm người dùng

### 11.1 Entry point

Lệnh dự kiến dưới đây là contract UX. Codex có thể điều chỉnh tên flags nhưng README, test và chương trình phải thống nhất; không để README chứa lệnh chưa tồn tại.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe main.py --help
.\.venv\Scripts\python.exe main.py --network offline menu
.\.venv\Scripts\python.exe -m pytest -q
```

Nếu Windows không có Python launcher `py`, hướng dẫn dùng `python -m venv .venv` sau khi kiểm tra phiên bản. Dùng trực tiếp `.venv\Scripts\python.exe` để không buộc thay đổi PowerShell ExecutionPolicy.

### 11.2 Menu đề xuất

```text
BITCOIN SCRIPT LAB 02 — Network: OFFLINE / TESTNET4 / REGTEST

TASK 1 — P2PKH
  1. Create / list wallets
  2. Show P2PKH address and script
  3. Find UTXOs / funding evidence
  4. Build and preview unsigned transaction
  5. Sign, verify and trace
  6. Broadcast confirmed-by-user signed draft

TASK 2 — MULTISIG 2-OF-2
  7. Create signer keys and multisig address
  8. Find multisig UTXOs
  9. Build / export unsigned draft
 10. Sign separately as Alice or Bob
 11. Import signatures, combine, verify and trace
 12. Broadcast confirmed-by-user signed draft

TESTING & EVIDENCE
 13. Run offline educational demo
 14. Show transaction history and refresh status
 15. Export sanitized evidence
  0. Exit
```

- Có `--help`, subcommand tương đương menu, error message thân thiện, exit codes khác 0 nếu lỗi. Nhập sai thì không crash. Ctrl+C thoát an toàn.
- Ví dụ subcommands: `wallet create`, `wallet show`, `utxo list`, `p2pkh build`, `p2pkh sign`, `multisig create`, `multisig build`, `multisig sign`, `multisig combine`, `tx verify`, `tx broadcast`, `tx status`, `demo offline`, `evidence export`.
- Không có menu hiển thị private key. Không đưa WIF vào command-line flags vì shell history/process list có thể lộ. Nếu cần import secret dùng file bảo vệ hoặc input không echo, và chỉ chấp nhận khóa test hợp lệ.
- Broadcast phải preview lại thông tin chính; yêu cầu người dùng gõ xác nhận có network và một phần TXID hoặc xác nhận rõ ràng tương đương. Mặc định hủy; không auto broadcast từ demo, unit test hoặc UI rerun.
- Dữ liệu mặc định dùng ví dụ rõ nhãn, không prefill địa chỉ người khác để giao dịch công khai.

## 12. Giao diện web Streamlit (nâng cao, sau P0/P1)

Nếu core và test đã ổn, triển khai UI để demo chuyên nghiệp nhưng đơn giản. Không tạo frontend React/backend riêng, không yêu cầu login, DB hoặc deploy public. UI chỉ chạy localhost; ghi rõ đây là công cụ học tập, không phải production wallet.

### 12.1 Các màn hình

| Page | Thành phần |
|---|---|
| Overview | Mạng hiện tại, trạng thái Task 1/2, số UTXO thực hoặc demo, hướng dẫn faucet, cảnh báo testnet-only |
| Wallets | Tạo/load alias, public key/address, copy public info, locking script |
| P2PKH Lab | Stepper Wallet → Funding → Build → Sign → Verify → Broadcast → Status |
| Multisig Lab | Ordered public keys, redeemScript, address, UTXO, unsigned draft, 0/2–2/2, ký riêng, combine và verify |
| Script Visualizer | Từng opcode, stack trước/sau, next/back/reset, kết quả verifier |
| Transactions | Lịch sử, raw hex/ASM, input/output, amount, fee, explorer, trạng thái có timestamp |
| Tests & Evidence | Kết quả test thực đã lưu, chạy offline scenario tùy chọn, xuất JSON/Markdown đã sanitize |
| Theory | UTXO, P2PKH/P2SH, ECDSA, stack, giới hạn và lưu ý |

### 12.2 Thiết kế UX

- Giao diện sạch, sidebar rõ ràng, tông trung tính/xanh hoặc cam Bitcoin, trạng thái bằng text và màu; không lạm dụng gradient/animation.
- Không hardcode dashboard balance, fake TXID, fake PASS. Khi offline thì gắn nhãn fixture; khi chưa funding hiển thị 0 UTXO/pending hoặc unavailable chính xác.
- Mọi thao tác thay đổi state qua form submit hoặc button rõ ràng; dùng session state theo draft/network, không dùng global cached secret. Không tái sinh wallet, ký lại hoặc broadcast do Streamlit rerun.
- Nút broadcast disabled khi chưa verify, thiếu signature, draft thay đổi, network offline, fee không hợp lệ; vẫn phải xác nhận ở tầng service, không chỉ kiểm tra UI.
- Hiển thị lỗi API có hướng xử lý, không dump traceback chứa bí mật. Copy chỉ dữ liệu công khai.
- Không dùng icon/badge thành công cho giao dịch chưa confirmed. Phân biệt `Local verified`, `Broadcast accepted`, `Confirmed`.

## 13. Chiến lược kiểm thử và test cases

### 13.1 Các tầng test

1. **Unit/offline:** chạy không internet và không Bitcoin Core. Dùng fixture raw prevout/UTXO giả lập và key chỉ dành cho test; kiểm tra mã hóa, xây dựng/ký/verify transaction, lỗi đầu vào và HTTP mock.
2. **Integration/Regtest:** nếu có Bitcoin Core, dùng chain cục bộ, wallet funding thật trong regtest, kiểm tra mempool policy và trạng thái UTXO. Không bắt unit tests phụ thuộc node.
3. **Manual/Testnet4:** người dùng thực hiện faucet và xác nhận broadcast; ghi TXID thực và confirmation. Không chạy bằng `pytest` mặc định.

### 13.2 Ma trận test bắt buộc

| ID | Nhóm | Tình huống | Kết quả kỳ vọng |
|---|---|---|---|
| W01 | Wallet | Tạo key hợp lệ và P2PKH address | Public key, address, checksum hợp lệ |
| W02 | Wallet | Reload alias | Address/key không đổi |
| W03 | Wallet | Alias trùng | Không ghi đè khóa |
| W04 | Wallet | Mainnet address/WIF ở luồng testnet | Reject |
| W05 | Wallet | Multisig duplicate pubkey | Reject |
| P01 | P2PKH | Đúng Alice key và prevout | Verify PASS |
| P02 | P2PKH | Public key khác hash đã khóa | Verify FAIL |
| P03 | P2PKH | Pubkey đúng nhưng chữ ký của key khác | Verify FAIL |
| P04 | P2PKH | Sửa output amount sau khi ký SIGHASH_ALL | Verify FAIL |
| P05 | P2PKH | Sửa recipient sau khi ký | Verify FAIL |
| P06 | P2PKH | Prevout script không khớp sender | Reject trước khi ký |
| M01 | Multisig | Hai key hợp lệ, redeemScript đúng | Address/script đúng |
| M02 | Multisig | Thiếu cả hai chữ ký | Verify FAIL / finalize reject |
| M03 | Multisig | Chỉ chữ ký A | Verify FAIL / finalize reject |
| M04 | Multisig | Chỉ chữ ký B | Verify FAIL / finalize reject |
| M05 | Multisig | A đúng, B sai | Verify FAIL |
| M06 | Multisig | Cả hai chữ ký đúng, đúng order | Verify PASS |
| M07 | Multisig | Duplicate chữ ký A thay B | Verify FAIL |
| M08 | Multisig | Chữ ký sai thứ tự trong raw script | Verify FAIL |
| M09 | Multisig | Wrong redeemScript | Verify FAIL tại P2SH hash check |
| M10 | Multisig | Thiếu dummy OP_0 | Verify FAIL |
| M11 | Multisig | Dummy không rỗng | Core reject; local nếu flag được hỗ trợ |
| M12 | Multisig | Tamper output sau ký | Verify FAIL |
| M13 | Multisig | Import chữ ký của draft khác | Reject |
| M14 | Multisig | Ký B trước A, combine đúng pubkey order | Verify PASS |
| M15 | Multisig | Partial signature từ người không thuộc redeemScript | Reject |
| T01 | Transaction | Input 100000, output 60000 + 39000 | Fee = 1000 (fixture) |
| T02 | Transaction | Amount <= 0 hoặc float | Reject |
| T03 | Transaction | Không đủ tiền + fee | Reject |
| T04 | Transaction | Change dưới dust | Policy xử lý có cảnh báo hoặc reject |
| T05 | Transaction | Fee vượt max | Reject |
| T06 | Transaction | TXID endian và serialize roundtrip | Khớp fixture/API thư viện |
| T07 | Transaction | Outpoint trùng | Reject |
| T08 | Transaction | Prevout value/index/hex sai | Reject |
| T09 | Transaction | Actual fee rate thấp hơn target | Không broadcast; yêu cầu rebuild/re-sign |
| T10 | Transaction | Spend-all | Output = input - fee; no change |
| A01 | API | UTXO response hợp lệ | Parse đúng, satoshi integer |
| A02 | API | Empty UTXO | Thông báo chưa có funding, không crash |
| A03 | API | Timeout / 429 / 5xx | Bounded retries GET, lỗi rõ |
| A04 | API | JSON lỗi / TXID sai | Reject dữ liệu |
| A05 | API | Broadcast response TXID khác local | Không ghi thành công; kiểm tra lại |
| A06 | API | POST timeout | Status UNKNOWN, không tự retry POST |
| A07 | API | User hủy broadcast | Không gọi POST |
| A08 | API | Offline mode | Không có HTTP request |
| S01 | Storage | Export evidence / draft / signature | Không có WIF/private key/secret field |
| S02 | Storage | Dữ liệu khác network | Reject hoặc lưu tách biệt |
| S03 | Storage | JSON corrupt | Lỗi rõ; không ghi đè/auto reset |
| R01 | Regtest | Funding → P2PKH spend | Core accepted, mine block, output đúng |
| R02 | Regtest | Funding → multisig spend | Core accepted, mine block, output đúng |
| R03 | Regtest | Thiếu chữ ký / dummy sai | testmempoolaccept reject |
| R04 | Regtest | Double-spend UTXO đã confirmed spent | Core reject |
| R05 | Regtest | Output total vượt input | Core reject |
| N01 | Testnet4 manual | Faucet → P2PKH funding | Actual TXID/vout |
| N02 | Testnet4 manual | P2PKH spending | Accepted + confirmation khi có block |
| N03 | Testnet4 manual | Funding P2SH | Actual TXID/vout |
| N04 | Testnet4 manual | Multisig spending | Accepted + confirmation khi có block |

### 13.3 Test quality

- Đối với negative script tests, dựng giao dịch sai và gọi verifier thực, không chỉ assert service chặn input. Có thể đồng thời test service validation riêng.
- Test fixture phải có prevout script và value nhất quán với raw transaction. Không dùng UTXO random mà gọi là UTXO thật trên chain.
- Không dùng `assert True`, skip toàn bộ test, mock signature verification để làm pass các crypto test. Chỉ mock transport/network cho unit tests.
- Ghi expected và observed result riêng. Negative test pass nghĩa là hệ thống từ chối đúng kỳ vọng, không phải giao dịch sai được chấp nhận.
- Mark integration tests opt-in, ví dụ `pytest -m regtest`; nếu Core không chạy, báo skip với reason. Unit tests chạy mặc định `pytest -q`.
- Lưu kết quả test có timestamp, command, số pass/fail/skip thực tế, versions và mode. Chỉ tạo file log bằng chạy lệnh thật, không viết số giả.

## 14. Regtest — phương án tái lập không cần faucet (nâng cao)

- Hướng dẫn cài Bitcoin Core từ nguồn chính thức, kiểm tra version. Không tự cài hệ thống nếu chưa được cho phép. Dùng `bitcoind -regtest` với datadir riêng, RPC chỉ localhost và auth cookie hoặc cấu hình an toàn; không bind RPC public.
- Tạo/load wallet funding riêng, lấy địa chỉ mining, mine ít nhất 101 block để có coinbase mature. Dùng wallet RPC `sendtoaddress` gửi vào P2PKH/P2SH được tạo từ chương trình Python, mine block xác nhận.
- Dùng raw tx lookup/gettxout đúng chain để lấy prevout thật. Nếu getrawtransaction cần txindex hoặc blockhash, dùng phương án đúng theo node; không giả định txindex bật.
- Tạo signed tx bằng core Python của project; `testmempoolaccept` với raw hex; nếu allowed thì `sendrawtransaction` trong demo Regtest, mine block; query output và kiểm tra UTXO cũ đã spent.
- Dùng fixture/UTXO mới cho negative test trước khi spend, sau đó dùng UTXO đã spent để thử double-spend. Không tạo xung đột với giao dịch khác của sinh viên.
- Không xóa datadir hiện có; tạo thư mục riêng, shutdown node do script tự khởi chạy nếu cần. Ghi rõ môi trường `REGTEST`, không tạo public explorer link.
- Regtest là bằng chứng integration chất lượng cao nhưng không tự thay thế R04/R05/R07/R08 trên testnet công khai.

## 15. Task 3 — tài liệu, phân tích và báo cáo

### 15.1 THEORY.md và phân tích bảo mật

Viết tài liệu giải thích bằng tiếng Việt dễ hiểu, có sơ đồ UTXO và bảng trace; đối chiếu với chính source code của project. Sinh viên phải có khả năng tự giải thích các nội dung sau:

- Private key, public key, P2PKH/P2SH address, HASH160, ECDSA, DER signature, SIGHASH_ALL, transaction serialization và txid byte order.
- Locking script và unlocking script; tại sao P2SH cần redeemScript; tại sao cần dummy OP_0; tại sao thứ tự chữ ký quan trọng; sự khác biệt giữa local verify và node validation.
- UTXO, outpoint, fee/change, double-spend, mempool và confirmation.
- Phân biệt Bitcoin Script với Solidity/Ethereum: UTXO spending condition vs account/stateful contract; giới hạn vòng lặp/tài nguyên.

| Tiêu chí | P2PKH | P2SH 2-of-2 |
|---|---|---|
| Số khóa cần ký | 1 | 2 khóa khác nhau |
| Điều kiện khóa | Hash public key | Hash redeemScript |
| Bằng chứng mở khóa | Signature + public key | Dummy + 2 signatures + redeemScript |
| Lộ một private key | Có thể mất UTXO tương ứng | Chưa đủ 2 chữ ký nếu khóa kia an toàn |
| Mất một key không có backup | Mất khả năng chi tiêu | Không đủ chữ ký, có thể khóa tài sản vĩnh viễn |
| Phối hợp | Đơn giản | Cần cả hai bên thống nhất draft và ký |
| Kích thước input/fee | Thường nhỏ hơn | Thường lớn hơn ở cùng fee rate |

Phân tích tối thiểu bốn tình huống dựa trên kết quả thật: lộ private key, mất một key, thay đổi output sau khi ký, double-spend. Nêu rõ double-spend là kiểm tra trạng thái UTXO của node chứ không riêng Script. Giải thích multisig không bảo đảm an toàn nếu hai khóa cùng bị lộ hoặc người ký không kiểm tra nội dung giao dịch; 2-of-2 có nhược điểm availability. Escrow có bên trung gian thường phù hợp 2-of-3 hơn; đây chỉ là ví dụ mở rộng.

Ưu điểm Bitcoin Script: xác minh phi tập trung, điều kiện chi tiêu xác định, hỗ trợ chữ ký/đa chữ ký/timelock, giới hạn tài nguyên. Hạn chế: không Turing-complete, không vòng lặp tùy ý, khó lập trình stack, giới hạn tính linh hoạt, multisig legacy có overhead. Không tuyên bố Bitcoin Script hoàn toàn không có khả năng smart contract.

### 15.2 Tài liệu bắt buộc trong project

| File | Nội dung |
|---|---|
| README.md | Mục tiêu, requirements, cài đặt Windows/Linux, CLI/UI commands đã kiểm tra, network, security, cấu trúc, offline demo, testnet demo, test, limitations, references |
| docs/DEMO_GUIDE.md | Hướng dẫn từng bước Task 1/2, lệnh thật, output kỳ vọng, điều kiện chuyển bước, ảnh cần chụp |
| docs/THEORY.md | Kiến thức bản chất, sơ đồ, opcode, giải thích chữ ký và multisig |
| docs/TEST_PLAN.md | Ma trận test, cách chạy, expected/actual, phân biệt unit/integration/manual |
| docs/IMPLEMENTATION_STATUS.md | Feature matrix, trạng thái PASS/FAIL/PENDING/SKIPPED, command/results thật, blockers |
| docs/TROUBLESHOOTING.md | Lỗi thực tế và cách khắc phục; tình huống dự phòng ghi rõ là giả định |
| docs/REPORT_OUTLINE.md | Dàn ý báo cáo, placeholder thông tin thành viên và bằng chứng còn thiếu |

### 15.3 Hình ảnh và evidence

Chỉ chụp màn hình thật khi chạy, không tạo screenshot giả. Không cần ảnh cho mọi thao tác nhỏ. Có thể gộp các mục trong một hình để giữ giới hạn 15 trang.

| Hình dự kiến | Nội dung | Nguồn |
|---|---|---|
| 1 | Public key, P2PKH address, script ASM/hex | CLI/UI |
| 2 | Funding TXID, output Alice, UTXO | Explorer + CLI |
| 3 | Unsigned transaction, inputs/outputs, fee/change | CLI/UI |
| 4 | Signed transaction + local verify + trace tiêu biểu | CLI/UI |
| 5 | Spending TXID, output Bob, confirmation | Explorer |
| 6 | Wrong key/signature/tamper bị từ chối | CLI/test |
| 7 | Hai public key, redeemScript và P2SH address | CLI/UI |
| 8 | Funding TXID và UTXO multisig | Explorer + CLI |
| 9 | Một chữ ký 1/2, không thể finalize/verify | CLI/UI |
| 10 | Đủ 2 chữ ký, combine và verify PASS | CLI/UI |
| 11 | Multisig spending TXID và confirmation | Explorer |
| 12 | Tổng hợp kết quả kiểm thử | pytest / log thật |

`evidence export` tạo JSON và/hoặc Markdown chỉ chứa dữ liệu công khai, mode/network, timestamp, TXID, outpoint, amount/fee, script và status. Không đưa private key, WIF, secret env, RPC credentials, đường dẫn chứa thông tin cá nhân không cần thiết. Raw transaction đã ký có thể được broadcast bởi bất kỳ ai có bản raw đó, vì vậy chỉ export raw signed tx công khai sau khi giao dịch đã được người dùng chủ động broadcast; với draft chưa gửi, ưu tiên local preview và không chia sẻ file evidence chứa chữ ký. Không công khai partial signature khi chưa được người dùng đồng ý. Không sửa kết quả test thủ công thành PASS.

### 15.4 Quy định báo cáo của giảng viên (§7, trang 6)

**Bắt buộc giữ đúng yêu cầu gốc:**

- Thư mục có tên Group’s ID; bên trong có thư mục `Code` chứa toàn bộ project và `Report.pdf`; executable là tùy chọn.
- `Report.pdf` tối đa 15 trang, font 12pt, theo quy cách single page của đề (xem lưu ý mục 1).
- Có thông tin thành viên; cấu trúc project; nhận xét thiết kế/triển khai; mô tả hệ thống hoạt động, flow, thành phần, tương tác; khó khăn thực tế và cách khắc phục; bài học thu được.
- Liệt kê toàn bộ link/sách liên quan tới bài nộp. **DO NOT insert your source code in the report.** Không chèn source code hoặc ảnh chụp source code. Sử dụng sơ đồ, bảng, giải thích Script ở mức khái niệm, opcode/stack và minh chứng thực nghiệm thay thế.
- Báo cáo tiếng Việt hoặc Anh. Nén `Group’s ID.zip` đúng tên. Sai quy định nộp bài bị 0 điểm; đạo văn/gian lận có thể bị 0 điểm toàn môn theo đề.

### 15.5 Dàn ý báo cáo (đề xuất 14–15 trang, tính cả bìa và tài liệu tham khảo)

| Phần | Trang dự kiến | Nội dung |
|---|---:|---|
| Bìa | 1 | Tên trường/khoa/môn, Lab 02, nhóm, thông tin thành viên |
| Mục lục | 1 | Mục lục và danh mục hình nếu đủ chỗ |
| 1. Tổng quan và lý thuyết | 2 | Mục tiêu, UTXO, key/address, Script |
| 2. Thiết kế hệ thống | 2 | Kiến trúc, công nghệ, module, lưu trữ, flow |
| 3. Task 1 — P2PKH | 3 | Điều kiện khóa/mở khóa, trace, funding/spending, hình thật |
| 4. Task 2 — Multisig | 3 | RedeemScript, ký độc lập, kiểm thử thiếu/đủ chữ ký, hình thật |
| 5. Task 3 — Kiểm thử và phân tích | 1 | Test matrix tóm tắt, so sánh, security tradeoffs |
| 6. Khó khăn, bài học, kết luận | 1 | Trải nghiệm thật, limitations và kết quả |
| Tài liệu tham khảo | 1 | Tất cả nguồn đã sử dụng |
| **Tổng** | **15** | Có thể giảm trang, không được vượt |

Codex tạo `REPORT_OUTLINE.md` và có thể tạo LaTeX template 12pt A4 một cột hoặc nguồn tài liệu tương đương nếu có môi trường hỗ trợ. Không tự điền MSSV/tên nhóm/trường, không tự viết trải nghiệm cá nhân như sự thật, không chèn TXID/ảnh chưa có. Dùng placeholder `[SINH VIÊN BỔ SUNG]`, `[PENDING TESTNET EVIDENCE]` cho phần thiếu. Chỉ xuất `Report.pdf` bản nộp cuối sau khi dữ liệu thật và thông tin thành viên đã được bổ sung; nếu tạo PDF nháp thì tên `Report_DRAFT.pdf`, ghi rõ chưa sẵn sàng nộp. Kiểm tra số trang, font, hình, lỗi tiếng Việt sau khi render.

## 16. Roadmap triển khai theo milestone

### Milestone 0 — Khảo sát

- [ ] Đọc PDF, đặc tả, repo và git status.
- [ ] Kiểm tra Python, dependency/API compatibility, thiết lập plan ngắn.
- [ ] Ghi các assumptions, blocker, lựa chọn network và công nghệ vào status file.

### Milestone 1 — Khởi tạo project

- [ ] Tạo cấu trúc thư mục, requirements, config, .gitignore, model, exception types.
- [ ] CLI help/menu chạy được. Default offline, mainnet bị từ chối.
- [ ] Test config/model, storage, wallet cơ bản.

### Milestone 2 — Wallet & transaction core

- [ ] Sinh/load key, P2PKH address, multisig public key validation, script builders.
- [ ] Backend interface, fixture, integer satoshi, prevout validation, fee/change, serialization.
- [ ] Kiểm thử key persistence, byte order, fee/change và input validation.

### Milestone 3 — Task 1 offline

- [ ] Dựng funding fixture nhất quán, tạo spending tx, ký P2PKH và verify thật.
- [ ] Trace opcode; test đúng/sai key/signature, tampered transaction.
- [ ] CLI flow P2PKH chạy end-to-end offline. Không broadcast.

### Milestone 4 — Task 2 offline

- [ ] Hai key khác nhau, redeemScript, P2SH address.
- [ ] Draft → sign A → sign B → combine → verify với P2SH flag.
- [ ] Tách signer, partial signature import/export nếu khả thi, đủ negative tests.
- [ ] Trace P2SH và redeemScript, giải thích OP_0 và order.

### Milestone 5 — Public backend và kiểm thử mock

- [ ] Testnet4 REST API, timeout/retry/error handling, UTXO/status/fee.
- [ ] Safe broadcast preview và confirmation, local txid check, status UNKNOWN khi timeout.
- [ ] Mock API tests, verify không gọi mainnet/không POST khi hủy/offline.

### Milestone 6 — Integration Regtest (nếu khả thi)

- [ ] Node cục bộ, wallet funding, mine mature blocks.
- [ ] Funding/spend P2PKH và multisig, testmempoolaccept, mine, kiểm tra output.
- [ ] Negative consensus/policy tests. Nếu không chạy được, skip rõ ràng.

### Milestone 7 — Manual Testnet4

- [ ] Hướng dẫn sinh viên tạo/load wallet và nhận faucet đúng mạng.
- [ ] Sinh viên funding Task 1, ký/verify, xác nhận broadcast, lưu TXID.
- [ ] Sinh viên funding Task 2, ký A/B, xác nhận broadcast, lưu TXID.
- [ ] Kiểm tra confirmation và output thực tế; cập nhật evidence/status.
- [ ] Nếu chưa có test BTC hoặc người dùng chưa xác nhận, giữ milestone PENDING; không giả hoàn thành.

### Milestone 8 — Hoàn thiện trải nghiệm

- [ ] CLI sạch, error handling, history/status, evidence export.
- [ ] UI Streamlit nếu thời gian và môi trường cho phép. Reuse core, không fake data.
- [ ] Kiểm tra không tiết lộ bí mật, không tự broadcast, không regenerate keys khi rerun.

### Milestone 9 — Task 3 và chuẩn bị nộp

- [ ] README, demo guide, theory, test plan, implementation status, troubleshooting, report outline.
- [ ] Chạy toàn bộ unit tests; kiểm tra lại hướng dẫn cài đặt trên môi trường sạch nếu có thể.
- [ ] Tạo dàn ý báo cáo, thu thập dữ liệu thật, sinh viên bổ sung trải nghiệm/thông tin nhóm.
- [ ] Kiểm tra quy định ZIP và report. Không đóng gói bản nộp cuối khi còn placeholder bắt buộc.

## 17. Definition of Done — tiêu chí nghiệm thu tổng thể

| Tiêu chí | Bằng chứng bắt buộc |
|---|---|
| Cài đặt tái lập | Requirements đúng, README và lệnh chạy hoạt động |
| P2PKH core | Signed tx thật về mật mã, script verify pass, wrong signature fail |
| P2SH core | 2-of-2 redeemScript, ký đúng order, P2SH verify pass, one-signature fail |
| Public Testnet Task 1 | Funding TXID/vout + spending TXID thật, đúng output |
| Public Testnet Task 2 | Funding TXID/vout + spending TXID thật, đủ hai chữ ký |
| Fee/change | Test integer arithmetic, no accidental burn, actual fee rate checks |
| Network safety | Offline no HTTP/broadcast; mainnet blocked; testnet explicit confirmation |
| Key management | Persist/reload, không ghi đè, không xuất secret, không commit secret |
| Negative tests | Kết quả verifier thật; regtest policy checks nếu có |
| Documentation | Hướng dẫn, kiến trúc, theory, testcase, troubleshooting và sources |
| Submission | Group ID, Code, Report.pdf ≤15 trang, 12pt, không source code trong report |

**Không tuyên bố hoàn thành toàn bộ lab chỉ vì unit tests pass.** Dùng các trạng thái sau trong `IMPLEMENTATION_STATUS.md`:

- `NOT_STARTED`: chưa triển khai.
- `IMPLEMENTED_UNTESTED`: đã có code, chưa kiểm thử.
- `PASS_OFFLINE`: đã chạy và pass unit/offline test.
- `PASS_REGTEST`: có bằng chứng node regtest chấp nhận.
- `PENDING_USER_ACTION`: chờ faucet, key được cấp hoặc xác nhận broadcast.
- `BROADCAST_ACCEPTED`: public backend đã trả TXID khớp, chưa chắc confirmed.
- `CONFIRMED_TESTNET`: đã kiểm chứng confirmation trên đúng mạng.
- `FAILED` / `BLOCKED` / `SKIPPED`: ghi lý do và bước tiếp theo.

Không dùng một status PASS cho toàn project nếu các tiêu chí thuộc nhiều tầng chưa được thực hiện.

## 18. Đóng gói và bàn giao

Cấu trúc dự kiến (GroupID phải được sinh viên cung cấp):

```text
<GroupID>.zip
└── <GroupID>/
    ├── Code/
    │   ├── main.py
    │   ├── src/
    │   ├── tests/
    │   ├── docs/
    │   ├── README.md
    │   ├── requirements.txt
    │   ├── requirements-dev.txt
    │   └── .env.example
    └── Report.pdf
```

- Bao gồm file cần thiết để cài và chạy, source code, fixture public, docs và ảnh/bằng chứng đã sanitize nếu cần. Không đưa `.git`, `.venv`, cache, `.env`, WIF, secrets, RPC auth cookie, private backups hoặc data không cần thiết vào ZIP.
- Kiểm tra archive entries và mở lại ở thư mục tạm; không xóa repo gốc. Kiểm tra file report đúng tên, page count và đủ nội dung. Nếu ZIP chưa đủ tiêu chí, ghi `NOT_READY_FOR_SUBMISSION` thay vì nộp.
- Không tự gửi bài lên LMS hoặc email. Bàn giao để sinh viên tự xác minh và nộp.

### Mẫu báo cáo kết quả cuối của Codex

```text
1. Tổng quan: đã triển khai những gì và network/mode nào.
2. Cấu trúc: file mới/sửa và vai trò.
3. Cách chạy: lệnh setup, CLI, demo offline, tests, UI nếu có.
4. Kết quả kiểm thử: lệnh đã chạy, pass/fail/skip thật, môi trường.
5. Task 1: offline/regtest/public evidence, funding/spending TXID nếu thực có.
6. Task 2: offline/regtest/public evidence, funding/spending TXID nếu thực có.
7. Blockers: điều chưa hoàn thành, nguyên nhân và thao tác sinh viên cần làm.
8. Report: file outline/draft, danh sách hình và thông tin còn thiếu.
9. Checklist nộp: READY hoặc NOT_READY_FOR_SUBMISSION và lý do.
```

## 19. Tài liệu tham khảo và yêu cầu ghi nguồn

Nguồn chính của yêu cầu: `Lab 02.pdf`, tr. 1–6. Các nguồn bên ngoài dưới đây là tài liệu kỹ thuật để triển khai, không thay đổi yêu cầu giảng viên. Codex kiểm tra link/version phù hợp với môi trường và ghi vào README/report các nguồn thực sự sử dụng.

1. Bitcoin Developer Guide — Transactions: https://developer.bitcoin.org/devguide/transactions.html
2. Bitcoin Developer Guide — Testing Applications: https://developer.bitcoin.org/examples/testing.html
3. python-bitcoinlib repository: https://github.com/petertodd/python-bitcoinlib
4. Low-level P2PKH example: https://github.com/petertodd/python-bitcoinlib/blob/master/examples/spend-p2pkh-txout.py
5. Low-level P2SH example: https://github.com/petertodd/python-bitcoinlib/blob/master/examples/spend-p2sh-txout.py
6. Mempool Testnet4 REST API: https://mempool.space/testnet4/docs/api/rest
7. Mempool Testnet4 Explorer: https://mempool.space/testnet4
8. BIP 16 — Pay to Script Hash: https://github.com/bitcoin/bips/blob/master/bip-0016.mediawiki
9. BIP 147 — NULLDUMMY: https://github.com/bitcoin/bips/blob/master/bip-0147.mediawiki
10. BIP 94 — Testnet 4: https://bitcoin.org/bip/94/
11. Bitcoin Core RPC testmempoolaccept: https://developer.bitcoin.org/reference/rpc/testmempoolaccept.html
12. Bitcoin Core official website: https://bitcoincore.org/

Không copy đoạn mã ví dụ nguyên khối mà không hiểu, không xóa license/attribution nếu sử dụng mã có license. Ghi đúng nguồn, thư viện, version và mức độ sử dụng AI theo yêu cầu của môn học. Sinh viên cần tự kiểm tra, chạy, giải thích và đảm bảo việc sử dụng Codex được phép theo quy định của giảng viên.

## 20. Lệnh giao nhiệm vụ ngắn cho Codex

Sau khi đặt `LAB02_CODEX_SPEC.md` và `Lab 02.pdf` vào thư mục project, gửi Codex nội dung sau:

> Hãy đọc kỹ toàn bộ LAB02_CODEX_SPEC.md và Lab 02.pdf. Đây là yêu cầu triển khai chính thức của tôi cho project Lab 02 Bitcoin Script. Hãy kiểm tra workspace hiện tại rồi trực tiếp xây dựng project theo từng milestone trong file, ưu tiên hoàn thành core Task 1 P2PKH và Task 2 P2SH Multisig 2-of-2, kiểm thử offline, backend Testnet4, CLI và tài liệu trước khi làm UI. Viết code thực tế, chạy test, sửa lỗi và cập nhật docs/IMPLEMENTATION_STATUS.md bằng kết quả thật. Không dùng mainnet, không tự broadcast public testnet, không giả TXID hoặc kết quả test. Nếu cần tôi nhận BTC faucet, xác nhận giao dịch hoặc bổ sung thông tin nhóm, ghi rõ bước và lệnh để tôi thực hiện. Cuối cùng bàn giao hướng dẫn chạy và demo chi tiết, danh sách việc còn thiếu, dàn ý báo cáo đúng quy định giảng viên. Không chỉ trả lời bằng kế hoạch; hãy triển khai các file trong workspace ngay trong phạm vi quyền cho phép.

---

**Kết thúc đặc tả.** Các ví dụ, cấu trúc dự kiến và kỳ vọng trong tài liệu không phải kết quả chạy thực tế. Việc nghiệm thu cần dựa trên chương trình, kiểm thử và giao dịch thật do sinh viên kiểm chứng.
