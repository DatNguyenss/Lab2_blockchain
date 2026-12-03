# Bản chất Bitcoin Script và project

## UTXO và chữ ký

```mermaid
flowchart LR
  U[UTXO: txid + vout + 100000 sat] --> T[Giao dịch dùng toàn bộ input]
  T --> B[Bob: 60000 sat]
  T --> C[Change Alice: 39000 sat]
  T -. phần chênh lệch .-> F[Fee: 1000 sat]
```

Các số trên là **ví dụ arithmetic**, không phải fee mặc định hay giao dịch đã
confirmed. Phí không có output miner trong giao dịch này; miner thu chênh lệch
qua coinbase theo quy tắc block. Ví tổng hợp UTXO, không trừ số dư tài khoản.
Outpoint là `(txid, vout)`; vout đếm từ 0. Raw hex là serialization đầy đủ;
TXID là double SHA256 serialization không witness, hiển thị đảo byte so với digest.
`transaction.decode` kiểm tra roundtrip, `OutPoint` thư viện xử lý byte order.

Private scalar hợp lệ trong secp256k1 được sinh bằng CSPRNG; public key nén 33
byte do thư viện dẫn xuất. HASH160 = RIPEMD160(SHA256(data)). Base58Check chứa
version, hash và checksum; address không phải public key hay private key.
WIF là secret. Testnet3/4/Signet chia sẻ encoding legacy, không suy ra chain từ `m/n/2`.

`legacy(..., 1)` trong p2pkh/multisig tính sighash **SIGHASH_ALL** theo quy tắc
Bitcoin; ECDSA tạo DER signature, append một byte `01`. DER mã hóa r/s; low-S
giảm một dạng malleability. Sighash khác signature và khác TXID. TXID legacy có
thể phụ thuộc scriptSig; chữ ký cam kết outputs/input theo sighash chứ không ký
nguyên raw transaction đã chứa chính chữ ký. Đổi output sau ký làm chữ ký mất hiệu lực.

## P2PKH

Locking script 25 byte: `OP_DUP OP_HASH160 <PKH> OP_EQUALVERIFY OP_CHECKSIG`.
Unlocking script: `<sigA || 01> <pubA>`. Sighash sử dụng scriptPubKey của prevout
thật. `src/p2pkh.py` ký; `script_engine.verify` gọi interpreter thật.

| Bước | Stack sau bước (đáy → đỉnh, top ở phải) |
|---|---|
| PUSH signature, PUSH pubkey | sigA, pubA |
| OP_DUP | sigA, pubA, pubA |
| OP_HASH160 | sigA, pubA, HASH160(pubA) |
| PUSH expected PKH | sigA, pubA, actual hash, expected hash |
| OP_EQUALVERIFY | sigA, pubA; nếu hash khác thì dừng lỗi |
| OP_CHECKSIG | boolean chữ ký; false khiến điều kiện chi tiêu không đạt |

CHECKSIG thông thường đẩy boolean; không mô tả nó luôn lập tức throw khi signature
sai. Verifier còn xét kết quả cuối và các flags. Wrong key khác hash bị từ chối;
đúng pubkey nhưng chữ ký key khác cũng bị từ chối. Tests gọi verifier thực cho cả hai.

## P2SH 2-of-2

RedeemScript: `OP_2 <pubA> <pubB> OP_2 OP_CHECKMULTISIG` (71 byte với key nén).
Locking script: `OP_HASH160 <HASH160(redeemScript)> OP_EQUAL` (23 byte).
ScriptSig: `OP_0 <sigA> <sigB> <redeemScript bytes>`. Sighash phải dùng
**redeemScript**, không dùng P2SH scriptPubKey.

| Phase | Thao tác và stack |
|---|---|
| scriptSig push-only | dummy, sigA, sigB, redeemScript |
| scriptPubKey | HASH160(redeem), expected hash, OP_EQUAL phải true |
| P2SH unwrap | Khôi phục dữ liệu mở khóa, bỏ redeem ra để thực thi |
| redeemScript | dummy, sigA, sigB, 2, pubA, pubB, 2 |
| CHECKMULTISIG | Đọc threshold/keys/signatures, tiêu thụ dummy, kiểm tra order |

OP_0 đẩy vector rỗng. Dummy là đặc điểm lịch sử CHECKMULTISIG; NULLDUMMY yêu cầu
nó rỗng. OP_2 đẩy số 2. Chỉ kiểm tra hash redeemScript chưa đủ; bật **P2SH** để
thực thi redeemScript. Chữ ký phải khớp thứ tự keys dù bên B ký trước A.
`multisig.combine` verify mật mã từng partial, kiểm tra draft/input/member và
chống duplicate signer trước assemble; verifier P2SH chạy lần cuối.

Draft ID là hash canonical JSON gồm network, unsigned bytes, prevouts, outputs,
redeemScript, sighash và metadata. ID không phải chữ ký hay sự ủy quyền; signer
vẫn cần đọc preview và kiểm chứng prevout. Nếu một người sửa draft rồi tính lại
ID, chữ ký cũ vẫn không hợp lệ trên sighash mới.

CLI `tx verify ... --trace` lấy snapshots trước opcode từ callback của btclib,
thêm nhãn phase, stack sau từ snapshot tiếp theo cùng phase. END/điểm lỗi có thể
không có stack_after. Trace là công cụ giáo dục; PASS lấy từ verify_input trả về
không lỗi, không từ việc vẽ bảng. Không dùng trace làm consensus oracle.

## Giới hạn và phân tích bảo mật

| Tiêu chí | P2PKH | P2SH 2-of-2 |
|---|---|---|
| Số khóa cần ký | 1 | 2 khác nhau |
| Khóa funds vào | Hash pubkey | Hash redeemScript |
| Mở khóa | Signature + pubkey | Dummy + hai signatures + redeemScript |
| Lộ một khóa | Đủ quyền chi tiêu UTXO | Chưa đủ nếu khóa còn lại an toàn |
| Mất khóa không backup | Mất khả năng chi tiêu | Mất một khóa cũng có thể khóa vĩnh viễn |
| Phối hợp | Một bên | Hai bên phải đồng ý cùng draft |
| Kích thước input/phí | Nhỏ hơn thông thường | Lớn hơn ở cùng fee rate |

- **Lộ khóa:** tests cho thấy đúng khóa có thể ký, sai khóa không mở được UTXO.
  Suy luận: ai có khóa có quyền tương ứng. Chưa thực hiện lộ khóa trên testnet.
- **Mất một khóa:** tests 0/2, 1/2 bị verifier từ chối. Suy luận: 2-of-2 có rủi ro
  availability; cần backup và phối hợp. Không tuyên bố đã thử mất dữ liệu thật.
- **Thay output sau ký:** tests sửa amount/recipient, verifier từ chối do SIGHASH_ALL.
  Multisig không bảo vệ nếu hai bên cùng ký draft độc hại hoặc hai khóa đều lộ.
- **Double-spend:** Script không biết trạng thái toàn chain. Offline fixture không
  mô phỏng mempool/consensus và có thể dùng lại để học. Service recheck backend và
  node mới quyết định UTXO spent; vẫn có race. Regtest test đã viết nhưng chỉ ghi
  bằng chứng node khi chạy opt-in thành công. Public double-spend chưa thử.

Escrow có bên trung gian thường dùng 2-of-3 để giảm phụ thuộc hai bên; đây là ví
dụ mở rộng, project chỉ 2-of-2. Local verified ≠ mempool accepted ≠ confirmed.
Reorg có thể thay đổi confirmed, vì vậy status có timestamp và có lệnh refresh.

Bitcoin Script dựa trên stack, xác định, không Turing-complete, không có vòng lặp
tùy ý. Nó biểu diễn điều kiện **chi tiêu UTXO** và hỗ trợ smart contracts có giới
hạn, khác môi trường account/state của Solidity/Ethereum. Ưu: các node cùng
xác minh, chữ ký/multisig/timelock, giới hạn tài nguyên. Nhược: khó viết stack,
ít linh hoạt, legacy multisig tốn bytes và phối hợp. OP_CHECKLOCKTIMEVERIFY ràng
buộc locktime/sequence theo loại và giá trị; project chỉ giải thích, không triển khai timelock.

Nguồn: Bitcoin Transactions, btclib Script API, BIP16/BIP147 liên kết trong README.
