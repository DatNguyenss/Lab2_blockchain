# Giao diện local — thực hiện Task 1 và Task 2

## Khởi động và lưu dữ liệu

Tại project root trong PowerShell:

```powershell
.\.venv\Scripts\python.exe web.py
```

Mở **http://localhost:8501**. Giữ terminal chạy, nhấn `Ctrl+C` để dừng.
Nếu cổng bận: `web.py --port 8502` rồi mở http://localhost:8502.
Không thêm dependency, không cần Bitcoin Core khi dùng Testnet4/3 hoặc Offline.
Regtest cần node/cookie riêng theo REGTEST_GUIDE. File `.env` không tự được đọc.

Trang chính là workspace lưu lâu dài, mặc định Testnet4 ở lần mở đầu. Chọn mạng
ở góc trên; trình duyệt nhớ mạng và draft đã chọn. Ví, quỹ, draft, partial,
signed transaction và history dùng chung với CLI trong `data/<network>/`.
Khởi động lại vẫn mở được giao dịch trong danh sách. `--data-dir` đổi storage root.
Không xóa dữ liệu ví khi bắt đầu một giao dịch mới.

Ví testnet được tạo ngày 04/12/2026 trong workspace này: `alice`, `bob`, quỹ
`vault`. Nếu đã thấy chúng, dùng lại, không cần tạo thêm. Chưa có bằng chứng
funding/broadcast public tại thời điểm nâng cấp. Các địa chỉ nằm trên card ví.

## Tạo ví và Script

1. Chọn đúng mạng trước khi tạo ví. Testnet3/4 có thể cùng dạng địa chỉ nhưng là
   các blockchain khác nhau; không chuyển file giữa hai mạng.
2. Nhập tên ví, bấm **Tạo khóa & địa chỉ**. Tên không trùng; key secp256k1 được
   sinh thật bằng core. Xem địa chỉ, public key nén, HASH160 và locking script.
3. Private WIF không hiển thị hay download qua HTTP. Nó được lưu local trong
   `data/<network>/secrets/<alias>.json` theo cơ chế bảo vệ file hiện có.
   Sao lưu thư mục secrets ở nơi local riêng trước khi nhận coin. WIF plaintext
   chỉ dành cho test key; file ACL/mode không phải mã hóa.
4. Tạo quỹ 2-of-2 bằng tên riêng và hai public key khác nhau. Có thể chọn public
   key từ ví đang có hoặc dán public key của người khác. Không cần private key
   để tạo địa chỉ P2SH. RedeemScript chứa thứ tự key A rồi B.

## Task 1 — P2PKH trên public testnet

1. Chọn **Testnet4**, **Task 1 P2PKH**, ví gửi `alice`.
2. Sao chép địa chỉ nhận funding. Tự mở [faucet Testnet4](https://coinfaucet.eu/en/btc-testnet4/)
   bằng link trên giao diện, hoàn thành CAPTCHA/hạn mức và yêu cầu test coin.
   Chỉ gửi địa chỉ công khai, không gửi private key. Faucet có thể không cấp coin.
3. Có TXID funding thì dùng ô tra cứu để xem output và trạng thái. Bấm **Tra UTXO**
   sau khi funding được xác nhận trong block. Danh sách chỉ trả UTXO confirmed;
   chưa thấy tiền không có nghĩa ví/khóa bị mất. Không dùng lại outpoint đã spent.
4. Chọn một UTXO; nhập địa chỉ người nhận, ví dụ địa chỉ `bob`, hoặc chọn địa chỉ
   ví/quỹ đã lưu từ gợi ý. Nhập số satoshi và fee rate. **Tra phí** chỉ đưa đề nghị.
   Mức 60.000 sat mặc định là ví dụ, phải giảm nếu coin nhận ít hơn amount + phí;
   có thể chọn **Gửi toàn bộ, trừ phí**.
5. Bấm **Tạo giao dịch chưa ký**, kiểm tra sơ đồ input, output người nhận, change
   và phí. Mở mục dữ liệu để xem outpoint, draft, scripts. Không ký nếu preview sai.
6. Chọn signer `alice`, bấm **Ký bằng ví đã chọn**, rồi **Xác minh Script**.
   PASS là kiểm tra local, chưa chứng minh node chấp nhận giao dịch.
7. Bấm **Xem trước & gửi giao dịch**. Hộp thoại nêu mạng, TXID, output, phí,
   fee rate và chuỗi xác nhận. Tự gõ đúng chuỗi để đồng ý; hủy/để trống không gửi.
   Đây là thao tác chủ động broadcast, server kiểm tra lại Script và UTXO trước gửi.
8. `BROADCAST_ACCEPTED` chưa phải confirmed. Bấm **Cập nhật trạng thái**, chờ
   `CONFIRMED_TESTNET`, xem block và output người nhận khớp draft; mở explorer.
9. Bấm **Tải bằng chứng JSON** sau khi refresh trạng thái; chụp màn hình thật của
   ví/Script, funding UTXO, preview, verify và spending confirmed cho báo cáo.

Nếu lỗi gửi/timeout có thể xuất hiện `UNKNOWN`. History được lưu trước POST và
giữ sau khi khởi động lại. Không tự gửi lại; cập nhật trạng thái/tra TXID trên
explorer trước. Nút gửi bị khóa cho các history khác REJECTED.

## Task 2 — P2SH multisig 2-of-2 trên public testnet

1. Tạo quỹ `vault` từ public key Alice và Bob nếu chưa có.
2. Nhận funding vào địa chỉ P2SH của quỹ bằng faucet nếu được hỗ trợ. Nếu không,
   dùng Task 1 với một ví đang có test coin: gửi một giao dịch funding riêng tới
   địa chỉ `vault`, ký bằng ví gửi, tự xác nhận broadcast và chờ block. Nếu giảng
   viên bắt buộc faucet trực tiếp vào P2SH, xác nhận phương án funding trung gian
   với giảng viên. Ghi lại funding TXID và đường đi thực tế.
3. Chọn **Task 2 P2SH 2-of-2**, sender `vault`, bấm **Tra UTXO**, chọn funding
   confirmed, nhập người nhận/amount hoặc spend-all/phí rồi tạo draft.
4. Chọn signer Bob, ký. Có 1/2 partial; **Thử chỉ 1 chữ ký** minh họa verifier từ chối.
5. Chọn signer Alice, ký. Bấm **Ghép đủ 2 chữ ký**, rồi **Xác minh Script**.
   Core sắp chữ ký theo thứ tự public key trong redeemScript, dù Bob ký trước.
   ScriptSig có dummy OP_0, hai chữ ký và redeemScript; xem ba phase stack.
6. Xem trước, tự xác nhận broadcast, cập nhật trạng thái và tải bằng chứng như Task 1.
   Change trở về quỹ P2SH. Chụp hình redeemScript, 1/2 FAIL, 2/2 PASS và kết quả mạng.

## Ký giữa các bên qua file

- Coordinator tải unsigned draft, chuyển cho mỗi signer đã đồng ý cùng giao dịch.
- Signer chạy workspace với store riêng (`web.py --port 8502 --data-dir signer-a`),
  nơi ví của mình đã được tạo từ đầu. Import unsigned draft đúng mạng, đối chiếu
  prevout/recipient/fee, ký bằng ví của mình và tải partial.
- Coordinator chọn đúng draft, import từng partial rồi combine. Chữ ký được kiểm
  tra mật mã và ràng buộc với draft/input/public key. Import lặp cùng signer không
  tăng số người ký; chữ ký sai/draft khác/mạng khác bị từ chối.
- Public key trong quỹ phải thuộc ví ở store signer tương ứng. Không thể tự tạo
  lại private key từ một địa chỉ/public key. Không trao đổi WIF giữa hai bên.
- File partial có khả năng ủy quyền chi tiêu, chỉ chuyển cho bên phối hợp theo
  chủ đích. Hai ví cùng máy chỉ mô phỏng hai vai bảo mật.

## Offline và phần demo cũ

Chọn **Offline · luyện tập** trên workspace để dùng đầy đủ chức năng local với
wallet/draft lưu lâu dài. Chỉ chế độ này có **Cấp UTXO mô phỏng**; không broadcast.
Fixture không mô phỏng sổ UTXO spent của node, có thể tái sử dụng khi học; không
chứng minh double-spend protection. TXID offline không có trên explorer.

Bài demo từng bước cũ vẫn ở **http://localhost:8501/demo**, dùng namespace riêng
`data/web-demo/<session>/offline`. Nó có nút tạo Alice/Bob, ký từng bên và trace;
reset/khởi động lại tạo session mới và không xóa dữ liệu cũ. Trang chính không
dùng namespace tạm này. Không dùng ví demo để nhận coin testnet.

## Kiểm tra và giới hạn

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest tests/test_workbench.py tests/test_webapp.py -v
```

Core hỗ trợ một input confirmed, legacy P2PKH/P2SH, integer satoshi, SIGHASH_ALL.
Không có mainnet, witness, nhiều input hay ví production. Trace dùng callback
btclib, không thay Bitcoin Core. Nhiều tab dùng chung dữ liệu file; bấm tải lại
để đọc thay đổi của tab khác. Broadcast/history và import không tự chạy khi mở trang.

Lượt kiểm tra HTTP mock dùng funding tổng hợp dù nhãn network là testnet4 nhằm
kiểm tra code transport/workflow; kết quả đó không phải bằng chứng public testnet.
Chỉ ghi hoàn thành Task 1/2 trên public testnet khi có funding/spending thật và
bằng chứng trạng thái tương ứng.
