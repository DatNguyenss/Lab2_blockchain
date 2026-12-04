# Hướng dẫn làm Lab 02 trên máy này

Hướng dẫn dùng **CMD** như terminal bạn đã mở. Project ở `Lab2_blockchain`; môi trường Python hiện có ở thư mục cha `Lab02\.venv`.

Khi thêm `--network testnet4`, CLI dùng REST API công khai của Mempool.space để đọc UTXO/fee/trạng thái và gửi giao dịch. `wallet create` chỉ tạo khóa/địa chỉ local; không cần cài Bitcoin Core. Mainnet không được hỗ trợ.

## Kết quả thực tế đã có

Bạn đã hoàn thành Task 1 và Task 2 trên Testnet4. Không cần chạy lại lệnh `broadcast`:

| Task | TXID chi tiêu | Trạng thái | Kết quả |
|---|---|---|---|
| P2PKH | `d23d31b86112ea5a13cd96c56d903778fbbcbe74e8162f213a537163eddbd3b6` | Confirmed, block 164747 | Bob 30,000 sat; Alice change 443,121 sat; phí 227 sat |
| P2SH 2-of-2 | `68c4d48eb91734f9514038fa2e0b0830403df6594d89983752b7edbc2956ecca` | Confirmed, block 164759 | Bob 30,000 sat; vault change 249,239 sat; phí 684 sat |

Evidence phù hợp là `task1-evidence.json` và `task2-evidence-confirmed.json`. Lệnh tạo mới draft/ký/broadcast bên dưới chỉ dùng nếu cần diễn tập lại với UTXO mới; không phát lại giao dịch cũ.

## 0. Mở project

```cmd
cd /d C:\CQ23\BlockChain\Lab02\Lab2_blockchain
..\.venv\Scripts\python.exe --version
```

Kết quả hiện tại là Python 3.12.13. Chỉ cần cài thư viện lần đầu hoặc khi thiếu:

```cmd
..\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
```

Chạy demo offline để hiểu luồng trước. Demo này không dùng Testnet, không cần coin và không broadcast:

```cmd
..\.venv\Scripts\python.exe main.py --network offline demo
```

## Task 1 — P2PKH: nhận và chi tiêu coin thử nghiệm

### 1. Tạo ví Alice và Bob

Chỉ tạo alias một lần. Nếu alias đã tồn tại, dùng `wallet show`, đừng tạo lại hoặc xóa dữ liệu ví.

```cmd
..\.venv\Scripts\python.exe main.py --network testnet4 wallet create alice
..\.venv\Scripts\python.exe main.py --network testnet4 wallet create bob
..\.venv\Scripts\python.exe main.py --network testnet4 wallet show alice
..\.venv\Scripts\python.exe main.py --network testnet4 wallet show bob
```

Từ kết quả, chép trường `address` của từng ví vào hai lệnh sau. Thay chữ `DAN_DIA_CHI...` bằng địa chỉ thật, không gõ nguyên chữ mẫu:

```cmd
set "ALICE_ADDRESS=mxEPxiB6rEpSBnzQqvGFrkVpHSVYAFaReK"
set "BOB_ADDRESS=mxo43tRm5eW3s9XQBK84uD5fWnK5oMaiQT"
```

`wallet show` chỉ in thông tin công khai. Không gửi private key/WIF cho faucet, bạn học hoặc chat; khóa riêng nằm trong `data\testnet4\secrets`.

### 2. Nhận Testnet4 BTC vào Alice

Mở faucet Testnet4 và nhập **địa chỉ Alice**. Nếu Mempool.space báo tài khoản không được phép, thử [Coinfaucet Testnet4](https://coinfaucet.eu/en/btc-testnet4/) hoặc dùng faucet mà giảng viên giới thiệu. Coinfaucet thông báo có lưu địa chỉ IP để chống lạm dụng. Chỉ nhập địa chỉ ví công khai, không nhập WIF/private key. Faucet có thể giới hạn lượt và thời gian chờ; coin Testnet không có giá trị như BTC thật.

Kiểm tra mạng và UTXO bằng lệnh:

```cmd
..\.venv\Scripts\python.exe main.py --network testnet4 utxo list %ALICE_ADDRESS%
..\.venv\Scripts\python.exe main.py --network testnet4 fees
```

Chỉ tiếp tục khi UTXO có `confirmed: true`. Ghi lại `txid`, `vout`, `value_sat` và block height. Nếu danh sách trống, chờ faucet xác nhận rồi chạy lại. Không tự nhập UTXO hoặc số tiền giả.

### 3. Tạo, ký và xác minh giao dịch Alice → Bob

Trong lần chạy đã hoàn thành, Alice dùng funding outpoint `5d4793abd3c06665acb2ea44c64e22d25c9f6d8ce8c57e7625bb1c8d42aca18e:0`; UTXO này đã được chi tiêu. Nếu diễn tập lại, lấy một UTXO confirmed **chưa tiêu** từ kết quả hiện tại, thay giá trị mẫu bên dưới bằng `txid:vout` mới. Nếu ví chỉ có một UTXO phù hợp, có thể bỏ `--outpoint`.

```cmd
set "FUNDING_OUTPOINT=REPLACE_WITH_UNSPENT_TXID:VOUT"
set "FEE_RATE=1"
set "SEND_SAT=30000"
```

`FEE_RATE=1` là mức target đã dùng khi Task 1; khi làm mới, xem lệnh `fees` và chọn mức phù hợp. Số gửi phải nhỏ hơn giá trị UTXO trừ phí. Nếu chỉ có một UTXO thì bỏ phần `--outpoint %FUNDING_OUTPOINT%`.

```cmd
..\.venv\Scripts\python.exe main.py --network testnet4 p2pkh build alice --to %BOB_ADDRESS% --amount %SEND_SAT% --fee-rate %FEE_RATE% --outpoint %FUNDING_OUTPOINT%
```

Chép `draft_id` vừa in vào biến rồi xem preview. Kiểm tra kỹ người nhận, số tiền, phí, tiền thừa và outpoint:

```cmd
set "DRAFT_ID=PASTE_NEW_DRAFT_ID_HERE"
..\.venv\Scripts\python.exe main.py --network testnet4 tx preview %DRAFT_ID%
```

Ký bằng ví Alice và kiểm tra Script cục bộ:

```cmd
..\.venv\Scripts\python.exe main.py --network testnet4 p2pkh sign %DRAFT_ID% --signer alice
..\.venv\Scripts\python.exe main.py --network testnet4 tx verify %DRAFT_ID% --trace
```

`verify` thành công chỉ chứng minh giao dịch hợp lệ theo verifier của project; nó chưa chứng minh mạng đã nhận giao dịch.

### 4. Broadcast và kiểm tra kết quả

Chỉ chạy bước này khi bạn đã xem preview và muốn gửi giao dịch. Chương trình sẽ in lại network, người nhận, số tiền và phí, rồi yêu cầu nhập đúng mã xác nhận. Nhấn Enter để hủy.

```cmd
..\.venv\Scripts\python.exe main.py --network testnet4 tx broadcast %DRAFT_ID%
```

Nếu được chấp nhận, chép TXID từ output. Kiểm tra trạng thái và output Bob:

```cmd
set "SPENDING_TXID=PASTE_TXID_FROM_BROADCAST_HERE"
..\.venv\Scripts\python.exe main.py --network testnet4 tx status %SPENDING_TXID%
..\.venv\Scripts\python.exe main.py --network testnet4 utxo list %BOB_ADDRESS%
..\.venv\Scripts\python.exe main.py --network testnet4 evidence export %DRAFT_ID% --out task1-evidence.json
```

Đợi `CONFIRMED_TESTNET` rồi mới export evidence cuối. Đối chiếu địa chỉ và số tiền output Bob; không nhầm với tiền thừa trả lại Alice. `BROADCAST_ACCEPTED` có nghĩa backend đã nhận TXID, còn `CONFIRMED_TESTNET` mới là đã vào block. Nếu báo `UNKNOWN` hoặc bị timeout, tra TXID qua `tx status`/explorer trước; không gửi lại mù quáng.

## Task 2 — P2SH multisig 2-of-2

### 1. Tạo địa chỉ multisig và nạp coin

Lấy hai trường `public_key_hex` từ `wallet show alice` và `wallet show bob`, rồi đặt biến:

```cmd
set "ALICE_PUBKEY=03ef4e8d796fdfaabb757d8e8c4ee47ee5d56649e69016d2dd08005fb015e85b0e"
set "BOB_PUBKEY=03d263f5a1d9daa3a9adfd6a2b3e83028cd42035dd1a0f9415eade8e84d36ed6cc"
```

Tạo vault theo thứ tự Alice=A, Bob=B. Đừng đổi thứ tự giữa lúc tạo và giải thích redeemScript:

```cmd
..\.venv\Scripts\python.exe main.py --network testnet4 multisig create vault --pub-a %ALICE_PUBKEY% --pub-b %BOB_PUBKEY%
```

Ghi lại `address`, `redeem_script_hex` và `script_pubkey_hex` trong output. Nếu alias `vault` đã có thì dừng và xem lại dữ liệu, không ghi đè.

Gửi Testnet4 BTC tới địa chỉ vault bằng faucet nếu faucet chấp nhận P2SH. Nếu không, có thể dùng Alice tạo một giao dịch riêng gửi tới vault theo đúng luồng build/sign/verify/broadcast ở Task 1; chỉ làm khi đã có coin và chờ giao dịch funding được confirmed. Nếu thiếu coin, cần faucet cấp thêm. Sau đó kiểm tra:

```cmd
set "VAULT_ADDRESS=2NEJN5fjyMXvWKBSmYWfZoK7FxG5sUnbwa8"
..\.venv\Scripts\python.exe main.py --network testnet4 utxo list %VAULT_ADDRESS%
```

### 2. Dựng giao dịch chi từ vault và đủ hai chữ ký

Lần chạy đã hoàn thành dùng vault UTXO `34c02bd3a922cd11cc74a38500c09c788ab470315d1c454078c6769a0f0a3e83:0`; outpoint đó đã được chi tiêu. Nếu diễn tập lại, chọn UTXO confirmed chưa tiêu từ danh sách hiện tại và thay placeholder bên dưới. Đặt số tiền/phí phù hợp:

```cmd
set "VAULT_OUTPOINT=REPLACE_WITH_UNSPENT_TXID:VOUT"
set "FEE_RATE=2"
set "SEND_SAT=30000"
..\.venv\Scripts\python.exe main.py --network testnet4 multisig build vault --to %BOB_ADDRESS% --amount %SEND_SAT% --fee-rate %FEE_RATE% --outpoint %VAULT_OUTPOINT%
```

Chép draft ID, đọc preview; rồi ký cùng draft bằng từng khóa Alice và Bob. Hai file partial chứa chữ ký, không chứa private key:

```cmd
set "MULTI_DRAFT=PASTE_NEW_DRAFT_ID_HERE"
..\.venv\Scripts\python.exe main.py --network testnet4 tx preview %MULTI_DRAFT%
..\.venv\Scripts\python.exe main.py --network testnet4 multisig sign %MULTI_DRAFT% --signer alice --out alice.partial.json
..\.venv\Scripts\python.exe main.py --network testnet4 multisig sign %MULTI_DRAFT% --signer bob --out bob.partial.json
..\.venv\Scripts\python.exe main.py --network testnet4 multisig combine %MULTI_DRAFT% alice.partial.json bob.partial.json
..\.venv\Scripts\python.exe main.py --network testnet4 tx verify %MULTI_DRAFT% --trace
```

Kết quả cho thấy hai chữ ký được ghép theo đúng thứ tự public key. Dùng hai alias trên một máy chỉ là mô phỏng hai người ký; để thể hiện hai bên độc lập, mỗi thành viên nên tự giữ khóa trên máy của mình và chỉ trao đổi public key, draft chưa ký và partial đã đồng ý chia sẻ.

### 3. Broadcast và lưu bằng chứng Task 2

Đọc lại preview. Nếu đồng ý gửi, nhập mã xác nhận được CLI yêu cầu:

```cmd
..\.venv\Scripts\python.exe main.py --network testnet4 tx broadcast %MULTI_DRAFT%
set "MULTI_TXID=PASTE_TXID_FROM_BROADCAST_HERE"
..\.venv\Scripts\python.exe main.py --network testnet4 tx status %MULTI_TXID%
..\.venv\Scripts\python.exe main.py --network testnet4 evidence export %MULTI_DRAFT% --out task2-evidence-confirmed.json
```

Chờ status `CONFIRMED_TESTNET`, rồi export vào `task2-evidence-confirmed.json`. Bản `task2-evidence.json` cũ từng ghi `MEMPOOL_OBSERVED` khi giao dịch còn chờ xác nhận; đã được dọn để tránh nhầm, không dùng làm evidence cuối.

## Task 3 — Báo cáo

Đọc [REPORT_OUTLINE.md](REPORT_OUTLINE.md) và [THEORY.md](THEORY.md). Báo cáo cần mô tả mục tiêu, cấu trúc project, luồng hoạt động, ưu/nhược điểm Bitcoin Script, khó khăn bạn thật sự gặp, bài học và tất cả nguồn tham khảo. Chỉ ghi TXID/confirmation, ảnh và trải nghiệm đã tự quan sát; không đưa source code hoặc WIF vào báo cáo.

PDF yêu cầu Report.pdf tối đa 15 trang, font 12pt, có thông tin thành viên và nén thư mục Group ID thành `GroupID.zip`. Cụm “single page” trong đề chưa rõ khi đứng cạnh giới hạn 15 trang; hỏi giảng viên nếu cách dàn trang phụ thuộc vào cụm này.

Demo offline và test tự động chỉ giúp kiểm tra tại máy; chúng không thay thế faucet, broadcast, confirmation hoặc bằng chứng Testnet thật. Trạng thái hiện tại nằm ở [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md).
