# Trạng thái triển khai và nghiệm thu Lab 02

## Nâng cấp workspace thao tác thật — 04/12/2026

- Trang `/` chuyển thành workspace lưu lâu dài dùng chung `data/<network>` với CLI.
  Thêm `src/workbench.py`, `web/workbench.html`, `web/workbench.js`, `web/workbench.css`.
  Bài demo cũ giữ tại `/demo` và namespace riêng `data/web-demo`.
- Giao diện hỗ trợ Testnet4/3, Offline và Regtest (cần node): tạo ví theo alias,
  public key/address/script, tạo P2SH từ hai public key, tra/chọn confirmed UTXO,
  địa chỉ nhận bất kỳ, amount/spend-all, fee/change/dust, ký/finalize/verify/trace,
  import/export draft/partial, mở lại draft, preview/broadcast có xác nhận tự gõ,
  status/actual outputs/explorer, history và evidence JSON có thông tin block.
- Đã tạo ví Testnet4 `alice`, `bob`, quỹ `vault`; private key chỉ lưu local,
  không có trong log hoặc source. Tên đã có được load lại, không ghi đè khóa.
- Đã thực hiện GET Testnet4 cho Alice và vault: cả hai **PENDING_FUNDING**, không
  có confirmed UTXO. Log [funding read-only](validation/testnet4-funding-readonly-20261204.json).
  Không thực hiện public broadcast, không có funding/spending TXID hay confirmation mới.
- Validation mới [latest.json](validation/latest.json): **129 passed, 2 skipped**,
  pip check, CLI help và offline demo exit 0; JS syntax checks exit 0.
  [Log pytest](validation/20261204T064908Z-3.txt).
- Chrome headless: tạo ví/quỹ, chọn funding, P2PKH và multisig B/A, thiếu chữ ký,
  tamper reject, import/export JSON, mở lại draft sau reload, trace playback,
  chuyển mạng và viewport 390px đều đạt, không JavaScript runtime error.
- Luồng broadcast trên trình duyệt được kiểm tra bằng **HTTP_MOCK** riêng:
  blank/wrong token/cancel không gửi, explicit submit accepted, chặn gửi lại,
  refresh confirmed và đối chiếu output, download evidence. Đây không phải
  bằng chứng giao dịch public testnet.
- Phần mềm đã có đầy đủ luồng thao tác Task 1/2 trong giới hạn core (một input,
  legacy P2PKH/P2SH). Nghiệm thu public Task 1/2 vẫn cần faucet, người dùng tự
  xác nhận từng broadcast và kết quả blockchain thật. Báo cáo/ZIP vẫn pending.

## Kiểm tra lại — 04/12/2026

- Đối chiếu lại đề PDF (Task 1/2/3 và quy định nộp), source, tests và artifact local.
- Chạy `.venv/Scripts/python.exe scripts/validate.py`: pip check, CLI help,
  toàn bộ pytest và demo offline với data tạm đều exit 0.
- Pytest: **121 passed, 2 skipped in 7.95s**; hai test Bitcoin Core Regtest
  chưa bật `LAB_REGTEST=1`. Không tìm thấy `bitcoind` trong PATH trong lượt kiểm tra.
- Demo: P2PKH/multisig local verified true, tampered output rejected true.
  `node --check web/app.js` exit 0. Không chạy lại browser QA trong lượt này;
  kết quả Chrome của ngày 03/12 được ghi riêng bên dưới.
- Log lượt mới: [latest.json](validation/latest.json),
  [pytest](validation/20261204T063447Z-3.txt),
  [demo](validation/20261204T063447Z-4.txt).
- Trong workspace hiện chỉ thấy data offline/web-qa; không thấy store testnet3/4,
  history broadcast public, ảnh trong docs/screenshots (ngoài .gitkeep),
  Report.pdf hay gói Group ID ZIP. Kết luận chỉ áp dụng cho dữ liệu trong workspace.
- Chưa hoàn tất yêu cầu nhận/chi tiêu test BTC thật của cả hai Task, báo cáo Task 3
  và đóng gói. Trạng thái vẫn **NOT_READY_FOR_SUBMISSION**.
- Giới hạn UI: offline, người nhận cố định Bob, chưa có import/export qua giao diện,
  chưa khôi phục phiên sau khi khởi động lại. Đây là giới hạn demo, không phải các
  yêu cầu bổ sung bắt buộc của đề. Luồng testnet/import/export hiện ở CLI.

## Bổ sung giao diện local — 03/12/2026

- Thêm `web.py`, `src/webapp.py`, `web/` và `docs/WEB_DEMO.md`.
- Demo offline từng bước: ví, funding fixture, build, ký, multisig combine,
  verify, trace stack có thanh trượt/tự chạy; thử sửa output và thiếu chữ ký.
- Dùng Python standard library HTTP server chỉ trên 127.0.0.1, không thêm dependency.
  UI không có broadcast hay public network; luồng testnet giữ ở CLI.
- Dữ liệu phiên tách ở `data/web-demo`, không dùng chung ví CLI hoặc testnet.
- Chạy lại toàn bộ pytest: **121 passed, 2 skipped** (Regtest chưa bật/node chưa chạy).
  JavaScript đã qua `node --check web/app.js`.
- Đã kiểm tra trên Chrome headless: thao tác P2PKH, sửa output bị từ chối,
  playback trace, multisig thiếu chữ ký bị từ chối, ghép B/A rồi verify PASS;
  không có JavaScript runtime error, không tràn ngang ở viewport 390px.
- Đây là phần bổ sung sau bàn giao dưới đây; trạng thái public testnet và bài nộp
  vẫn pending, không có bằng chứng broadcast/confirmation mới.

**Bàn giao 26/11/2026 (Asia/Saigon). Không tuyên bố hoàn thành toàn bộ lab.**
Task 1/2: **CORE_COMPLETE / PUBLIC_TESTNET_PENDING**.
Bài nộp: **NOT_READY_FOR_SUBMISSION**.

## Khảo sát và lựa chọn có căn cứ

- Đã đọc toàn bộ `LAB02_CODEX_SPEC.md` và `Lab 02.pdf`, 6 trang. Đề có đủ trong workspace.
- Workspace ban đầu chỉ có hai file trên. `git status --short` báo chưa phải Git repo;
  không có source sinh viên cần sửa, không tạo Git/commit tự động.
- Windows, Python **3.11.6**. Python launcher cũng có 3.14 nhưng chưa kiểm chứng
  project với 3.14; dùng 3.11.
- `python-bitcoinlib==0.12.2` cài được nhưng import wallet lỗi tìm OpenSSL DLL
  (`TypeError ... NoneType ... is not iterable`). Chuyển **btclib==2026.11.14**,
  **ecc==2026.11.14** theo §3.1, đã kiểm tra ký/verify legacy P2PKH/P2SH thật.
- Mainnet không hỗ trợ; mặc định offline, Testnet4 là transport công khai mặc định
  khi sinh viên lựa chọn. Không dùng prefix địa chỉ để suy ra chain.
- Chưa tìm thấy `bitcoind` trong PATH. Không tự cài Bitcoin Core hay khởi node khác.
- Chưa có faucet BTC, thông tin nhóm hoặc xác nhận public broadcast. Không gọi
  POST public, không tạo funding/spending TXID công khai, không tạo ảnh giả.

## Kết quả chạy thật

Môi trường chính `.venv` và môi trường **cài sạch `.venv-verify`** đều đã cài được
requirements và chạy tests. Môi trường sạch chỉ cài `requirements.txt` và
`requirements-dev.txt`, không cần python-bitcoinlib/pypdf cho runtime.

| Lệnh đã chạy | Kết quả thực tế |
|---|---|
| `py -3.11 -m venv .venv-verify` | Exit 0 |
| `.venv-verify/Scripts/python.exe -m pip install -r requirements.txt -r requirements-dev.txt` | Cài thành công toàn bộ pinned packages |
| `.venv-verify/Scripts/python.exe -m pip check` | `No broken requirements found.` |
| `.venv-verify/Scripts/python.exe main.py --help` | Exit 0, CLI subcommands hoạt động |
| `.venv-verify/Scripts/python.exe -m pytest -q` | **117 passed, 2 skipped**, không test fail |
| `.venv-verify/Scripts/python.exe main.py --network offline demo` với data tạm sạch | P2PKH/multisig local verified true; tampered output rejected true |
| Live backend `GET /testnet4/api/v1/fees/recommended` | SUCCESS, hour fee **1 sat/vB** tại thời điểm log; chỉ GET, chưa phải funding/broadcast |
| `icacls` test keys offline local | Chỉ SYSTEM và SID người dùng có F, không inherited Users/Authenticated Users |

Log thật: [latest.json](validation/latest.json),
[pytest](validation/20261126T014454Z-3.txt),
[offline demo](validation/20261126T014454Z-4.txt),
[API read-only](validation/live-api-readonly.json).
Các thời điểm log là UTC có timezone; con số fee không phải khuyến nghị cố định
cho giao dịch sau này. Có thể lưu lượt kiểm tra mới bằng
`.venv/Scripts/python.exe scripts/validate.py`; script không broadcast.

## Feature matrix

| Mục | Trạng thái | Bằng chứng / giới hạn |
|---|---|---|
| M0: đọc PDF/spec, khảo sát | PASS_OFFLINE | PDF 6 trang, môi trường như trên |
| M1: cấu trúc, config, CLI, mainnet block | PASS_OFFLINE | test_wallet/test_cli/test_storage |
| M2: wallet, prevout, fee/change, byte order | PASS_OFFLINE | test_wallet/test_transaction |
| M3: Task 1 core P2PKH | PASS_OFFLINE | Ký thật, verify thật, wrong key/signature/DER/tamper fail |
| M4: Task 2 core 2-of-2 | PASS_OFFLINE | B/A sign, combine đúng order; thiếu/sai/trùng/redeem/dummy fail |
| Ký riêng qua file / import/export draft | PASS_OFFLINE | CLI workflow test, partial crypto + draft binding |
| M5: Testnet4/3 REST | PASS_OFFLINE | HTTP mock các lỗi; Testnet4 fee endpoint GET live thành công |
| Safe public broadcast | PASS_OFFLINE | Mock xác nhận/hủy, prevout recheck, UNKNOWN persisted, no POST retry |
| Public broadcast thực | PENDING_USER_ACTION | Chưa có lần broadcast công khai; chưa có TXID public của lab |
| M6: Regtest backend + integration code | IMPLEMENTED_UNTESTED | RPC safety/Decimal unit pass; hai node integration cases SKIPPED |
| M7: Task 1 public funding/spending | PENDING_USER_ACTION | Sinh viên nhận faucet, ký, đọc preview, xác nhận, chờ block |
| M7: Task 2 public funding/spending | PENDING_USER_ACTION | Nhận P2SH faucet hoặc funding trung gian có ghi nhận |
| M8: CLI trace/history/status/evidence | PASS_OFFLINE | Snapshots btclib, export allowlist, raw chỉ sau broadcast chủ động |
| M8: UI P2 tùy chọn | WORKSPACE_IMPLEMENTED | 04/12: persistent wallets/drafts, luồng testnet và offline qua web, xem WEB_DEMO |
| M9: tài liệu và outline | PASS_OFFLINE | README, demo, theory, test plan, status, troubleshooting, outline |
| Report.pdf / GroupID.zip cuối | PENDING_USER_ACTION | Thiếu Group ID/thành viên, public evidence và báo cáo hoàn thiện |
| Linux / Python khác 3.11 | IMPLEMENTED_UNTESTED | Có hướng dẫn Linux, chưa chạy trong phiên này |

## Đối chiếu yêu cầu gốc

| Yêu cầu | Kết quả |
|---|---|
| R01: lý thuyết/UTXO/opcodes | Có THEORY, trace và giải thích kiểm chứng cục bộ |
| R02: môi trường/ví/faucet | Có setup, CLI wallet và hướng dẫn; faucet tự thao tác |
| R03: P2PKH script | PASS_OFFLINE |
| R04: faucet P2PKH thực | PENDING_USER_ACTION, chưa có funding TXID |
| R05: P2PKH spending thực | PENDING_USER_ACTION, chưa có spending TXID/confirmation |
| R06: redeemScript/P2SH | PASS_OFFLINE |
| R07: faucet multisig thực | PENDING_USER_ACTION, chưa có funding TXID |
| R08: multisig spending thực | PENDING_USER_ACTION, chưa có spending TXID/confirmation |
| R09: phân tích/báo cáo | THEORY/outline có cơ sở offline; trải nghiệm cá nhân chờ sinh viên |
| R10: Code/Report.pdf/Group ID ZIP | NOT_READY_FOR_SUBMISSION |

## Các file mới và vai trò

- Root: `main.py`, `README.md`, `requirements.txt`, `requirements-dev.txt`,
  `pyproject.toml`, `.gitignore`, `.env.example`.
- Core: `src/config.py`, `models.py`, `wallet.py`, `storage.py`, `transaction.py`,
  `script_engine.py`, `p2pkh.py`, `multisig.py`, `service.py`, `evidence.py`, `demo.py`,
  `cli.py`, `__init__.py`.
- Backend: `src/backends/base.py`, `offline.py`, `mempool.py`, `regtest.py`, `__init__.py`.
- Tests: `tests/conftest.py`, `test_wallet.py`, `test_p2pkh.py`, `test_multisig.py`,
  `test_transaction.py`, `test_api.py`, `test_storage.py`, `test_cli.py`,
  `test_regtest_backend.py`, `integration/test_regtest.py`, `fixtures/README.md`.
- Docs: `docs/DEMO_GUIDE.md`, `THEORY.md`, `TEST_PLAN.md`, `IMPLEMENTATION_STATUS.md`,
  `TROUBLESHOOTING.md`, `REGTEST_GUIDE.md`, `REPORT_OUTLINE.md`, `SUBMISSION_CHECKLIST.md`,
  `validation/` (log thật), `screenshots/.gitkeep` (chưa có ảnh).
- Scripts: `scripts/setup.ps1`, `scripts/validate.py`; `data/.gitkeep`.
- Runtime local: `.venv`, `.venv-verify`, `data/offline` và caches; loại khỏi đóng
  gói. Khóa demo được sinh CSPRNG, giữ local, không đưa vào tài liệu/export.

Hai file đề được giữ nguyên. Không có Report.pdf cuối, Group ID ZIP hay ảnh
minh chứng công khai được tạo trong phiên này.

## Việc sinh viên cần thực hiện tiếp

1. Chạy demo/tests và tự giải thích code theo THEORY/DEMO_GUIDE.
2. Tạo wallet **trên testnet4** (khác offline), sao lưu test key local, tự nhận faucet.
3. Theo DEMO_GUIDE thực hiện từng funding/build/sign/verify; tự xác nhận broadcast
   sau preview. Kiểm tra output người nhận và confirmation, export evidence.
4. Nếu muốn Regtest, tự chuẩn bị Core localhost, chạy opt-in theo REGTEST_GUIDE;
   không coi Regtest là thay thế R04/R05/R07/R08 nếu chưa được giảng viên đồng ý.
5. Bổ sung Group ID/thành viên, hình thật và trải nghiệm cá nhân vào báo cáo.
   Kiểm tra PDF/ZIP theo SUBMISSION_CHECKLIST trước nộp.

Giới hạn kỹ thuật được công khai: một input confirmed, legacy P2PKH/P2SH, không
coinbase trực tiếp, không witness/RBF; local verifier không thay consensus/node
policy. Storage WIF plaintext có hạn chế ACL, không mã hóa, chỉ test key.
