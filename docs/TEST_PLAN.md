# Kế hoạch và ma trận nghiệm thu

Unit/offline không cần mạng/Core; fixture ký ECDSA thật, interpreter thật.
HTTP được mock duy nhất ở lớp transport; fixture autouse chặn mọi HTTP chưa mock.
Negative test PASS nghĩa là giao dịch sai bị từ chối đúng kỳ vọng.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q -m 'not regtest'
# Sau khi cấu hình Core localhost và LAB_REGTEST=1:
.\.venv\Scripts\python.exe -m pytest -q -m regtest
```

| ID đặc tả | File / case | Expected | Actual thuộc tầng nào |
|---|---|---|---|
| W01–W05 | test_wallet | Key nén, checksum, reload ổn định, duplicate/mainnet reject | Unit/offline |
| P01 | test_p2pkh: valid_and_trace | Sign, verify thật PASS, opcode trace | Unit/offline |
| P02–P06 | test_p2pkh: real_verifier_rejects, wrong_key_precheck | Wrong pub/signature, DER, amount/recipient tamper reject | Unit/offline |
| M01 | test_wallet: multisig_structure | Redeem 71 B, P2SH 23 B | Unit/offline |
| M02–M12 | test_multisig: real_p2sh_verifier_rejects | Thiếu/sai/duplicate/order/redeem/dummy/tamper fail verifier | Unit/offline |
| M13–M15 | test_multisig: partial_binding, foreign_signer, reverse_signing_order | Import draft sai/outsider reject; B trước A vẫn pass | Unit/offline |
| T01–T05,T10 | test_transaction | Conservation, amount/int, insufficient/dust/max fee, spend-all | Unit/offline |
| T06–T09 | test_transaction | Hash TXID endian, roundtrip/trailing bytes, one input, prevout metadata, actual fee | Unit/offline |
| A01–A04 | test_api | UTXO confirmed/raw đối chiếu, empty, retry bounded, schema/error | HTTP mock |
| A05–A06 | test_api | TXID mismatch/POST timeout → UNKNOWN, không retry | HTTP mock |
| A07–A08 | test_api, test_cli | Hủy/offline không POST, demo không HTTP | Unit/offline |
| S01–S03 | test_storage | Allowlist export, no WIF/raw trước broadcast, network/path/corrupt reject | Unit/offline |
| CLI bổ sung | test_cli | P2PKH full flow, multisig file flow, help/menu/exit errors | Unit/offline |
| Web demo | test_webapp | P2PKH/multisig, tamper/missing reject, local API guards, assets | Unit/local HTTP |
| Workspace | test_workbench | Persistent reopen, import/export crypto binding, network isolation, preview/cancel/broadcast/UNKNOWN/spent/status/evidence | Unit/offline và backend mock |
| RPC safety | test_regtest_backend | Decimal sat exact, remote RPC reject | Unit/offline |
| R01–R05 | integration/test_regtest | Node funding/spend/mine/prevout, reject sig/dummy/overspend/double spend | Opt-in, SKIPPED nếu chưa bật |
| N01–N04 | DEMO_GUIDE | Faucet funding và spending hai Task, confirmed outputs | PENDING_USER_ACTION |

MVP từ chối tất cả transaction nhiều input (bao gồm duplicate) thay vì lặng lẽ chỉ
ký input 0. Dust test có explicit opt-in absorb; fee kiểm tra integer và giới hạn
cả draft lẫn actual signed vsize. Test T01 dùng ví dụ arithmetic 100000−60000−39000,
không tuyên bố là fee tự tính hay UTXO public.

Quan sát thực tế và con số pass/fail/skip cuối cùng được ghi ở
`IMPLEMENTATION_STATUS.md` và log chạy `docs/validation/`. Không điền PASS cho
integration/manual trước khi có node/public evidence. Không ghi đè log để làm đẹp
kết quả. Thời điểm log là UTC timezone-aware; ngày bàn giao dùng Asia/Saigon.
