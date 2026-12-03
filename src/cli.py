import argparse
import json
import os
from pathlib import Path
import sys

from .config import Config, NETWORKS
from .models import LabError
from .storage import Store, read_json, write_json
from .wallet import create_wallet, load_key, multisig_info, asm
from .transaction import build, validate_draft
from .service import LabService
from .evidence import export_evidence
from .demo import run_demo
from . import p2pkh, multisig


def emit(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def parser():
    p = argparse.ArgumentParser(description="Lab 02 Bitcoin Script — chỉ test key; mặc định OFFLINE_TEST")
    p.add_argument("--network", choices=NETWORKS, default=os.environ.get("LAB_NETWORK", "offline"))
    p.add_argument("--data-dir", type=Path, default=Path("data"), help="Root storage, tách theo mạng")
    cmds = p.add_subparsers(dest="command", required=True)
    wallet = cmds.add_parser("wallet", help="Tạo/list/show public wallet").add_subparsers(dest="action", required=True)
    for action in ("create", "show"):
        wallet.add_parser(action).add_argument("alias")
    wallet.add_parser("list")
    utxo = cmds.add_parser("utxo").add_subparsers(dest="action", required=True)
    utxo.add_parser("list").add_argument("address")
    fixture = cmds.add_parser("fixture", help="Chỉ OFFLINE_TEST").add_subparsers(dest="action", required=True)
    fund = fixture.add_parser("fund")
    fund.add_argument("address")
    fund.add_argument("--value", type=int, default=100000)
    fund.add_argument("--nonce", type=int, default=1)
    for kind in ("p2pkh", "multisig"):
        actions = cmds.add_parser(kind).add_subparsers(dest="action", required=True)
        if kind == "multisig":
            c = actions.add_parser("create")
            c.add_argument("alias")
            c.add_argument("--pub-a", required=True)
            c.add_argument("--pub-b", required=True)
        b = actions.add_parser("build")
        b.add_argument("sender", help="wallet alias hoặc multisig alias")
        b.add_argument("--to", required=True)
        money = b.add_mutually_exclusive_group(required=True)
        money.add_argument("--amount", type=int)
        money.add_argument("--spend-all", action="store_true")
        b.add_argument("--fee-rate", type=int, default=2)
        b.add_argument("--outpoint", help="txid:vout; bắt buộc chọn nếu có nhiều UTXO")
        b.add_argument("--absorb-dust", action="store_true", help="Chủ động đồng ý cộng change dust vào fee")
        s = actions.add_parser("sign")
        s.add_argument("draft", help="draft ID local")
        s.add_argument("--signer", required=True)
        if kind == "multisig":
            s.add_argument("--out", type=Path, required=True, help="Partial signature local, không tự chia sẻ")
            co = actions.add_parser("combine")
            co.add_argument("draft")
            co.add_argument("partials", type=Path, nargs=2)
    draft = cmds.add_parser("draft").add_subparsers(dest="action", required=True)
    ex = draft.add_parser("export")
    ex.add_argument("draft")
    ex.add_argument("--out", type=Path, required=True)
    im = draft.add_parser("import")
    im.add_argument("file", type=Path)
    tx = cmds.add_parser("tx").add_subparsers(dest="action", required=True)
    for action in ("preview", "verify", "broadcast"):
        t = tx.add_parser(action)
        t.add_argument("draft")
        if action == "verify":
            t.add_argument("--trace", action="store_true")
    st = tx.add_parser("status")
    st.add_argument("txid")
    tx.add_parser("history")
    ev = cmds.add_parser("evidence").add_subparsers(dest="action", required=True).add_parser("export")
    ev.add_argument("draft")
    ev.add_argument("--out", type=Path, required=True)
    cmds.add_parser("fees", help="Đề nghị fee backend, không tự tăng giới hạn")
    cmds.add_parser("demo", help="Offline end-to-end; chỉ chọn network offline")
    cmds.add_parser("menu", help="Menu gọn: demo, wallets và hướng dẫn subcommands")
    return p


def execute(args, config):
    service = LabService(config)
    store = service.store
    cmd = args.command
    if cmd == "wallet":
        if args.action == "create":
            emit(create_wallet(store, args.alias))
            print("Sao lưu test key cục bộ trước khi funding. Secret plaintext: data/<network>/secrets; không chia sẻ.")
        elif args.action == "show":
            emit(store.load("public", "wallet-" + args.alias))
        else:
            emit([store.load("public", a) for a in store.list("public") if a.startswith("wallet-")])
    elif cmd == "utxo":
        values = service.backend.get_utxos(args.address)
        emit([u.to_dict() for u in values])
        if not values:
            print("Chưa có UTXO confirmed phù hợp. Faucet do sinh viên thực hiện trên đúng mạng.")
    elif cmd == "fixture":
        if config.network != "offline":
            raise LabError("Chỉ OFFLINE_TEST được tạo fixture.")
        emit([u.to_dict() for u in service.backend.fund(args.address, args.value, args.nonce)])
    elif cmd in ("p2pkh", "multisig"):
        if args.action == "create":
            value = multisig_info(args.pub_a, args.pub_b, config.network, args.alias)
            store.save("public", "multisig-" + args.alias, value, exclusive=True)
            emit(value)
        elif args.action == "build":
            sender = store.load("public", ("wallet-" if cmd == "p2pkh" else "multisig-") + args.sender)
            utxos = service.backend.get_utxos(sender["address"])
            if args.outpoint:
                utxos = [u for u in utxos if f"{u.txid}:{u.vout}" == args.outpoint]
            value = build(config.network, utxos, sender["address"], args.to, args.amount, args.fee_rate,
                          sender.get("redeem_script_hex"), args.spend_all, args.absorb_dust)
            store.save("drafts", value["draft_id"], value)
            emit(value)
        elif args.action == "sign":
            draft = store.load("drafts", args.draft)
            emit(draft)  # Public review, no secret, before signature.
            service.validate_funding(draft)
            scalar = load_key(store, args.signer)
            if cmd == "p2pkh":
                signed = p2pkh.sign(draft, scalar, config.network)
                store.save("signed", args.draft, signed)
                emit(signed)
            else:
                partial = multisig.sign(draft, scalar, config.network)
                write_json(args.out, partial, exclusive=True)
                print("Đã ghi partial local 1/2; không công khai file chữ ký trước khi đồng ý chia sẻ.")
        else:
            draft = store.load("drafts", args.draft)
            value = multisig.combine(draft, [read_json(p) for p in args.partials], config.network)
            store.save("signed", args.draft, value)
            emit(value)
    elif cmd == "draft":
        if args.action == "export":
            value = store.load("drafts", args.draft)
            validate_draft(value, config.network)
            write_json(args.out, value, exclusive=True)
        else:
            value = read_json(args.file)
            validate_draft(value, config.network)
            store.save("drafts", value["draft_id"], value)
            emit(dict(draft_id=value["draft_id"], note="Unsigned draft imported; đối chiếu prevouts trước khi ký."))
    elif cmd == "tx":
        if args.action == "history":
            emit([store.load("history", x) for x in store.list("history")])
        elif args.action == "status":
            value = service.refresh(args.txid) if store.path("history", args.txid).exists() else service.backend.get_status(args.txid)
            emit(value)
            # Actual outputs let user check recipient value/script independently.
            emit(service.backend.get_transaction(args.txid))
        else:
            draft = store.load("drafts", args.draft)
            signed = store.load("signed", args.draft) if store.path("signed", args.draft).exists() else None
            if args.action == "preview":
                emit(draft)
                if signed:
                    emit(signed)
            elif not signed:
                raise LabError("Draft chưa ký/finalize.")
            elif args.action == "verify":
                value = service.verify_signed(draft, signed, args.trace)
                emit(value)
                if not value["ok"]:
                    raise LabError("Verify thất bại.")
            else:
                if config.network == "offline":
                    raise LabError("OFFLINE_TEST cấm broadcast.")
                emit(dict(network=config.network, txid=signed["txid"], inputs=draft["prevouts"],
                          outputs=draft["outputs"], fee_sat=draft["fee_sat"], vsize=signed["vsize"],
                          fee_rate_actual=signed["fee_rate_actual"], warnings=draft["warnings"]))
                token = service.confirmation_token(signed)
                print(f"Chỉ gửi nếu đồng ý network, recipient, amount và fee. Gõ chính xác '{token}' (Enter để hủy):")
                confirmation = input().strip()
                emit(service.broadcast(draft, signed, confirmation))
    elif cmd == "evidence":
        draft = store.load("drafts", args.draft)
        validate_draft(draft, config.network)
        signed = store.load("signed", args.draft) if store.path("signed", args.draft).exists() else None
        if signed:
            actual_verification = service.verify_signed(draft, signed)
            if not actual_verification["ok"]:
                raise LabError("Không export evidence thành công cho signed tx verify thất bại.")
            signed["verification"] = actual_verification
        path = store.path("history", signed["txid"]) if signed else None
        record = store.load("history", signed["txid"]) if path and path.exists() else None
        write_json(args.out, export_evidence(config, draft, signed, record), exclusive=True)
        print("Đã export allowlist public evidence; chưa broadcast thì không xuất raw/chữ ký.")
    elif cmd == "fees":
        emit(dict(target_sat_per_vbyte=service.backend.get_fee_rate()))
    elif cmd == "demo":
        if config.network != "offline":
            raise LabError("Demo chỉ dành cho OFFLINE_TEST; chọn --network offline.")
        emit(run_demo(config.data_root))
    elif cmd == "menu":
        while True:
            print("1. Wallet public list | 2. Demo offline | 3. Hướng dẫn lệnh | 0. Thoát")
            option = input().strip()
            if option == "0":
                break
            if option == "1":
                emit([store.load("public", a) for a in store.list("public")])
            elif option == "2" and config.network == "offline":
                emit(run_demo(config.data_root))
            elif option == "3":
                print("main.py --help; xem README.md và docs/DEMO_GUIDE.md cho Task 1/2.")
            else:
                print("Lựa chọn không hợp lệ hoặc demo yêu cầu offline.")


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    args = parser().parse_args(argv)
    try:
        config = Config(args.network, args.data_dir)
        print(f"BITCOIN SCRIPT LAB 02 — {config.label}")
        execute(args, config)
        return 0
    except (LabError, OSError, KeyError, TypeError, ValueError) as exc:
        # Do not print exception objects from libraries/file IO: could carry keys/credentials.
        message = str(exc) if isinstance(exc, LabError) else "Dữ liệu/thao tác không hợp lệ; kiểm tra file và hướng dẫn."
        print("Lỗi: " + message, file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("Đã hủy an toàn.", file=sys.stderr)
        return 130
