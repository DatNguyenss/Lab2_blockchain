# Demo Lab 02 bằng giao diện web local

Từ thư mục project, chạy trong PowerShell:

```powershell
.\.venv\Scripts\python.exe web.py
```

Giữ terminal này chạy rồi mở **http://localhost:8501** bằng Chrome hoặc Edge.
Nhấn `Ctrl+C` để dừng server. Không cần sửa `.env`, không cần Bitcoin Core,
không cần thư viện mới. Nếu cổng đang dùng, chạy với `--port 8502` rồi mở
http://localhost:8502. Server chỉ lắng nghe trên loopback của máy hiện tại.

## Task 1 — P2PKH

1. Bấm **Tạo ví Alice & Bob**; mở Public key & Script để xem địa chỉ và locking script.
2. Chọn **Task 1 P2PKH**, giữ UTXO mặc định 100.000 sat, bấm **Cấp UTXO**.
3. Giữ số tiền gửi Bob 60.000 sat, mức phí 2 sat/vB; bấm **Tạo giao dịch**.
4. Giải thích sơ đồ: input được chia thành output Bob, change Alice và phần phí.
   Phí không phải output. Mở dữ liệu giao dịch để xem outpoint và draft.
5. Bấm **Alice ký**, sau đó **Xác minh & xem Script**. Kết quả PASS là xác minh local.
6. Dùng Bước trước/Bước sau, thanh trượt hoặc Tự chạy để xem snapshot stack trước
   mỗi opcode. Đỉnh stack nằm trên cùng; dữ liệu hiển thị dưới dạng hex.
7. Bấm **Thử sửa output**. Bản sao giảm output Bob 1 sat nhưng giữ chữ ký cũ,
   nên kết quả FAIL. Bấm xác minh lại để thấy giao dịch gốc vẫn PASS.

## Task 2 — P2SH 2-of-2

1. Chọn **Task 2 Multisig 2-of-2**. Quỹ chung có redeemScript chứa hai public key.
2. Cấp UTXO và tạo giao dịch như Task 1; change trả về quỹ chung.
3. Bấm **Bob ký** trước, rồi **Thử chỉ 1 chữ ký**. Script từ chối vì chưa đủ 2-of-2.
4. Bấm **Alice ký**, **Ghép hai chữ ký**, rồi **Xác minh & xem Script**.
5. Giải thích ba phase: scriptSig, scriptPubKey và redeemScript. Bộ ghép sắp chữ ký
   theo public key A/B dù Bob đã ký trước. OP_0 là dummy rỗng của CHECKMULTISIG.
6. Thử sửa output, rồi xác minh giao dịch gốc để đối chiếu FAIL/PASS.

## Ý nghĩa và giới hạn

- Đây là **OFFLINE_TEST**: funding tổng hợp không nằm trên blockchain, không
  truy cập faucet, không broadcast, không có block confirmation. Không tra TXID
  này trên explorer. Funding fixture có thể tái sử dụng, không mô phỏng sổ UTXO
  đã spent của node; demo không chứng minh chống double-spend.
- Chữ ký ECDSA và Script verifier gọi trực tiếp core Python hiện có. Trace lấy
  từ callback của interpreter btclib, phục vụ học tập, không thay Bitcoin Core.
- Alice/Bob ở cùng máy chỉ mô phỏng hai vai; không phải hai bên có môi trường
  bảo mật độc lập. Trang không hiển thị WIF/private key; test keys lưu local theo
  cơ chế storage hiện có, trong `data/web-demo/<session>/offline/secrets`.
- Chuyển Task giữ tiến trình từng Task. Cấp lại UTXO hoặc tạo giao dịch mới xóa
  chữ ký/kết quả cũ của Task đó. Mỗi lần chạy server hoặc bắt đầu phiên mới tạo
  thư mục session mới, không xóa dữ liệu cũ; hiện không có chức năng mở lại phiên.
- Các tab trình duyệt dùng chung một server có chung phiên; tải lại trang để
  lấy trạng thái mới nếu thao tác từ tab khác. Demo phù hợp một người trình bày.
- Giao dịch public testnet vẫn làm theo [DEMO_GUIDE](DEMO_GUIDE.md).

## Kiểm tra

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_webapp.py -v
.\.venv\Scripts\python.exe -m pytest -q
```

Các test web kiểm tra luồng ký/xác minh, sửa output, thiếu chữ ký, ký B trước A,
reset/rebuild và API local. Kết quả FAIL trong tình huống thử lỗi là kết quả mong đợi.
