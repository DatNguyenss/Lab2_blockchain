# Demo Lab 02 bằng PowerShell

Mỗi terminal bắt đầu ở project root:

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python main.py --network offline demo
```

Kỳ vọng `local_verified: true` cho hai Task và `tampered_output_rejected: true`.
Đây là **OFFLINE_TEST**, không đem TXID lên explorer. Với các lệnh dưới, chuỗi
`[DRAFT_ID]`, `[TXID]`, `[TXID:VOUT]` là giá trị **phải lấy từ output thật**, không
gõ nguyên placeholder. Amount ví dụ 60.000 sat chỉ dùng khi funding đủ tiền.

## Task 1 — P2PKH trên Testnet4

1. Tạo một lần, sau đó luôn load bằng alias; nếu đã có alias, bỏ qua create.

```powershell
& $python main.py --network testnet4 wallet create alice
& $python main.py --network testnet4 wallet create bob
& $python main.py --network testnet4 wallet show alice
$alice = Get-Content -Raw data/testnet4/public/wallet-alice.json | ConvertFrom-Json
$bob = Get-Content -Raw data/testnet4/public/wallet-bob.json | ConvertFrom-Json
```

Chụp public key/address, PKH và script hex/ASM; không mở secrets. Sao lưu test key
local an toàn. Gửi **public address của Alice** vào faucet Testnet4:
https://coinfaucet.eu/en/btc-testnet4/ . Sinh viên tự thao tác CAPTCHA/hạn mức.
Không gửi WIF lên faucet/chat. Trang tồn tại không có nghĩa đã nhận được coin.

2. Chờ funding confirmed, lấy prevout thật.

```powershell
& $python main.py --network testnet4 utxo list $alice.address
& $python main.py --network testnet4 fees
```

Chưa có UTXO: giữ `PENDING_FUNDING`, kiểm tra đúng mạng, TXID funding trên
https://mempool.space/testnet4 . Lưu TXID, vout, value, block height thật.
Chỉ chọn confirmed, chương trình sẽ đối chiếu raw transaction. Nếu nhiều UTXO,
phải dùng `--outpoint` chọn một.

3. Build và đọc toàn bộ preview: recipient, amount, fee, change, outpoint.

```powershell
& $python main.py --network testnet4 p2pkh build alice --to $bob.address --amount 60000 --fee-rate 2 --outpoint '[TXID:VOUT]'
$draft = '[DRAFT_ID vừa in]'
& $python main.py --network testnet4 tx preview $draft
& $python main.py --network testnet4 p2pkh sign $draft --signer alice
& $python main.py --network testnet4 tx verify $draft --trace
```

Nếu số tiền funding nhỏ, chọn amount phù hợp hoặc `--spend-all` thay `--amount`.
Không sửa JSON để thay phí sau ký. Tạo draft mới, ký lại. Verify local PASS chưa
đồng nghĩa node chấp nhận. Raw signed chỉ xem local, chưa chia sẻ.

4. Chỉ khi đồng ý, chạy broadcast. Lệnh sẽ yêu cầu gõ network + prefix TXID,
Enter là hủy và không POST.

```powershell
& $python main.py --network testnet4 tx broadcast $draft
& $python main.py --network testnet4 tx history
& $python main.py --network testnet4 tx status '[SPENDING_TXID thật]'
& $python main.py --network testnet4 utxo list $bob.address
```

`BROADCAST_ACCEPTED` là backend trả TXID khớp local. Chờ status
`CONFIRMED_TESTNET`, block height/hash thật. `tx status` in actual outputs: đối chiếu
output Bob với address script/value, không nhầm change Alice. Nếu Bob đã chi tiêu,
output vẫn tồn tại trong tx nhưng không còn là UTXO.
POST timeout → `UNKNOWN`: tra TXID trên explorer và `tx status`, không gọi lại
broadcast. History giữ UNKNOWN kể cả bị ngắt giữa lúc gửi.

5. Xuất bằng chứng sau khi kiểm tra trạng thái.

```powershell
& $python main.py --network testnet4 evidence export $draft --out task1-evidence.json
```

Export không có secret; raw signed chỉ được đưa vào khi history cho biết đã
broadcast chủ động và trạng thái accepted/observed/confirmed. File output đã tồn
tại sẽ không bị ghi đè; chọn tên mới khi refresh evidence.

## Task 2 — P2SH 2-of-2

1. Dùng hai khóa test khác nhau, giữ thứ tự A=Alice, B=Bob cố định:

```powershell
& $python main.py --network testnet4 multisig create vault --pub-a $alice.public_key_hex --pub-b $bob.public_key_hex
$vault = Get-Content -Raw data/testnet4/public/multisig-vault.json | ConvertFrom-Json
& $python main.py --network testnet4 utxo list $vault.address
```

Chụp hai public key, redeemScript (71 byte), P2SH scriptPubKey (23 byte), address.
Tự nhận faucet tới P2SH nếu được hỗ trợ. Nếu faucet không hỗ trợ: có thể dùng
test coin của Bob hoặc Alice tạo **giao dịch funding riêng** bằng luồng Task 1,
`--to $vault.address`; lưu đường đi và hỏi giảng viên nếu bắt buộc faucet trực tiếp.
Không dùng lại outpoint đã spent. Mỗi funding cần confirmed trước build.

2. Coordinator build/export unsigned draft; mỗi signer chỉ cần khóa của mình:

```powershell
& $python main.py --network testnet4 multisig build vault --to $bob.address --amount 60000 --fee-rate 2 --outpoint '[MULTISIG_FUNDING_TXID:VOUT]'
$multiDraft = '[DRAFT_ID multisig vừa in]'
& $python main.py --network testnet4 draft export $multiDraft --out unsigned-vault.json
& $python main.py --network testnet4 multisig sign $multiDraft --signer alice --out alice.partial.json
```

Đây là 1/2; thiếu file Bob thì combine bị chặn. Chữ ký partial được lưu local,
không được tự ý đưa lên mạng. Signer phải đọc outputs và fee trên preview.

```powershell
& $python main.py --network testnet4 multisig sign $multiDraft --signer bob --out bob.partial.json
& $python main.py --network testnet4 multisig combine $multiDraft bob.partial.json alice.partial.json
& $python main.py --network testnet4 tx verify $multiDraft --trace
& $python main.py --network testnet4 tx broadcast $multiDraft
& $python main.py --network testnet4 tx status '[MULTISIG_SPENDING_TXID]'
& $python main.py --network testnet4 evidence export $multiDraft --out task2-evidence.json
```

Thứ tự file B/A vẫn combine đúng pubkey A/B. ScriptSig chứa **OP_0**, sigA, sigB,
redeemScript push bytes; verifier bật P2SH và NULLDUMMY.

3. Ký trên hai store độc lập (tùy chọn): tạo wallet `alice` ở `--data-dir signer-a`,
wallet `bob` ở `--data-dir signer-b` từ đầu; đưa **public keys** cho coordinator tạo
vault. Chuyển unsigned draft cho mỗi signer, sau đó trên từng store:

```powershell
& $python main.py --network testnet4 --data-dir signer-a draft import unsigned-vault.json
& $python main.py --network testnet4 --data-dir signer-a multisig sign $multiDraft --signer alice --out alice.partial.json
```

Bob làm tương tự với store/alias của mình. Mỗi signer tự tra prevout qua Testnet4
trước ký. Chỉ chuyển file partial cho coordinator sau khi đồng ý. Coordinator
không cần biết private key. Chạy hai alias cùng máy chỉ là mô phỏng hai bên.
Offline store riêng cần có raw funding fixture tương ứng để đối chiếu; không dùng
fixture offline để ký/broadcast trên testnet.

## Task 3 và hình minh chứng

Chạy `& $python -m pytest -q`, đọc THEORY và TEST_PLAN. Phân tích wrong key,
tampered output, mất khóa và double-spend; ghi riêng thực nghiệm và suy luận.
Chụp terminal/explorer thật, không source code: public wallet/script; funding
UTXO; preview amount/fee/change; local verify/trace; output Bob và confirmation;
redeemScript; một chữ ký chưa đủ; hai chữ ký hợp lệ; tổng kết pytest.
Không bịa ảnh/TXID/thành viên/khó khăn. Sinh viên tự bổ sung vào REPORT_OUTLINE.
