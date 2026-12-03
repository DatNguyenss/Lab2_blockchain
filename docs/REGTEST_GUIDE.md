# Bitcoin Core Regtest — integration tùy chọn

**Trạng thái hiện tại:** chưa tìm thấy `bitcoind` trong PATH, chưa chạy node;
không có bằng chứng PASS_REGTEST. Hai integration cases được skip khi chưa opt-in.
Không cần node để chạy unit tests/demo offline. Regtest không thay thế public testnet.

Sinh viên tự cài Bitcoin Core từ https://bitcoincore.org/en/download/ và kiểm tra
binary/version theo hướng dẫn chính thức. Không thay node/datadir đang dùng cho
việc khác. Ví dụ dưới tạo thư mục regtest riêng, chỉ RPC localhost:

```powershell
$labNodeDir = Join-Path $PWD 'local-regtest-node'
New-Item -ItemType Directory -Force $labNodeDir
# Chạy ở terminal riêng; tự thay đường dẫn bitcoind.exe đã kiểm tra.
& 'C:\Program Files\Bitcoin\daemon\bitcoind.exe' -regtest -server -datadir=$labNodeDir -rpcbind=127.0.0.1 -rpcallowip=127.0.0.1
```

Đường dẫn Bitcoin Core tùy bản cài, ví dụ chưa chạy trên máy này. Không mở RPC ra
internet, không copy cookie lên chat. Terminal thứ hai, cùng project root:

```powershell
$env:LAB_RPC_URL = 'http://127.0.0.1:18443'
$env:LAB_RPC_COOKIE = Join-Path $labNodeDir 'regtest\.cookie'
$env:LAB_REGTEST = '1'
.\.venv\Scripts\python.exe -m pytest -q -m regtest
```

Nếu terminal thứ hai chưa có `$labNodeDir`, đặt lại nó tới absolute path đã dùng
khi khởi node. Cookie tạo bởi node; không đưa user/password vào URL. Client kiểm
tra `getblockchaininfo.chain == regtest` trước thao tác.

`tests/integration/test_regtest.py` thực hiện **chỉ chain regtest**:

1. Tạo wallet node tên ngẫu nhiên riêng, mine 101 block để coinbase mature.
2. Tạo test keys project, node `sendtoaddress` 100.000 sat tới P2PKH hoặc P2SH,
   mine xác nhận; lấy output thật qua `scantxoutset` và raw prev tx có blockhash,
   không đòi txindex.
3. Tạo/ký bằng Python của project, gọi Core `testmempoolaccept` với giao dịch hợp lệ.
4. Multisig thiếu chữ ký/nonempty dummy, output vượt input: phải Core reject.
5. Gửi local regtest, mine block; `gettxout` input cũ phải null, output Bob đúng
   60.000 sat/script; gửi lại raw đã confirmed phải bị testmempoolaccept từ chối.
6. Unload wallet node vừa tạo. Không xóa datadir/wallet; kiểm tra thủ công nếu test lỗi.

Khi đã opt-in, node thiếu/sai chain phải fail rõ ràng, không tự skip để che lỗi.
Integration test có mining và send trên node regtest đã chọn; không chạy với node
chia sẻ công việc khác. CLI `--network regtest` cũng dùng backend này và vẫn cần
preview/xác nhận khi broadcast. Regtest không có explorer public.

Kết thúc bằng Ctrl+C tại terminal node foreground hoặc `bitcoin-cli -regtest
-datadir=<đúng thư mục> stop`. Không dừng node của sinh viên khác, không xóa data.
Lưu log thật vào evidence/status sau khi chạy, không sửa kết quả skip thành PASS.
