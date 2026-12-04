"""Persistent local UI operations for the two lab tasks; no secrets in responses."""
import hashlib
from dataclasses import replace
from pathlib import Path

from btclib.script.script import serialize

from . import multisig, p2pkh
from .config import Config
from .evidence import export_evidence
from .models import LabError, UTXO
from .service import LabService
from .storage import alias_name
from .transaction import build, decode, validate_draft
from .script_engine import verify
from .wallet import create_wallet, load_key, multisig_info, asm


class Workbench:
    def __init__(self, data_root=Path("data"), service_factory=LabService):
        self.data_root = Path(data_root)
        self.service_factory = service_factory

    def service(self, network):
        if network not in ("offline", "testnet4", "testnet3", "regtest"):
            raise LabError("Chọn offline, testnet4, testnet3 hoặc regtest; không hỗ trợ mainnet.")
        return self.service_factory(Config(network, self.data_root))

    def partials(self, store, draft):
        values = [store.load("signatures", key) for key in store.list("signatures")]
        return [p for p in values if p.get("draft_id") == draft["draft_id"]]

    def detail(self, service, draft_id):
        store = service.store
        draft = store.load("drafts", draft_id)
        validate_draft(draft, service.config.network)
        signed = store.load("signed", draft_id) if store.path("signed", draft_id).exists() else None
        record = (store.load("history", signed["txid"]) if signed and
                  store.path("history", signed["txid"]).exists() else None)
        partials = self.partials(store, draft)
        return dict(draft=draft, signed=signed, partials=partials, history=record,
                    script_sig_asm=asm(decode(signed["raw_tx_hex"]).vin[0].script_sig.hex()) if signed else None,
                    confirmation_token=service.confirmation_token(signed) if signed else None,
                    explorer_url=service.config.explorer(signed["txid"]) if signed and
                    service.config.network.startswith("testnet") else None)

    def snapshot(self, network="testnet4", selected=None):
        service = self.service(network)
        store = service.store
        public = [store.load("public", key) for key in store.list("public")]
        drafts = []
        for key in store.list("drafts"):
            draft = store.load("drafts", key)
            signed = store.load("signed", key) if store.path("signed", key).exists() else None
            history = (store.load("history", signed["txid"]) if signed and
                       store.path("history", signed["txid"]).exists() else None)
            drafts.append(dict(draft_id=key, script_type=draft["script_type"],
                               sender_address=draft["sender_address"], recipient=draft["outputs"][0]["address"],
                               amount_sat=draft["outputs"][0]["value_sat"], created_at=draft["created_at"],
                               txid=signed["txid"] if signed else None,
                               status=history["status"] if history else "SIGNED_LOCAL" if signed else "UNSIGNED"))
        drafts.sort(key=lambda d: d["created_at"], reverse=True)
        return dict(network=network, mode=service.config.label,
                    wallets=[p for p in public if "public_key_hex" in p],
                    vaults=[p for p in public if "redeem_script_hex" in p], drafts=drafts,
                    history=[store.load("history", key) for key in store.list("history")],
                    selected=self.detail(service, selected) if selected else None,
                    storage_path=str(store.root.resolve()))

    @staticmethod
    def save_partial(service, draft, partial):
        multisig.validate_partial(draft, partial, service.config.network)
        key = hashlib.sha256((draft["draft_id"] + partial["pubkey_hex"]).encode()).hexdigest()
        service.store.save("signatures", key, partial)

    def action(self, action, network="testnet4", draft_id=None, **values):
        service = self.service(network)
        store = service.store
        result = None
        if action == "create_wallet":
            result = create_wallet(store, values["alias"])
        elif action == "create_vault":
            alias = alias_name(values["alias"])
            vault = multisig_info(values["pub_a"], values["pub_b"], network, alias)
            store.save("public", "multisig-" + alias, vault, exclusive=True)
            result = vault
        elif action == "utxos":
            result = [u.to_dict() for u in service.backend.get_utxos(values["address"])]
        elif action == "fees":
            result = dict(fee_rate=service.backend.get_fee_rate())
        elif action == "fund":
            if network != "offline":
                raise LabError("Tạo funding mô phỏng chỉ được phép ở OFFLINE_TEST. Testnet cần faucet/coin thật.")
            result = [u.to_dict() for u in service.backend.fund(values["address"], values.get("value", 100000))]
        elif action == "build":
            kind = values["kind"]
            if kind not in ("p2pkh", "multisig"):
                raise LabError("Chọn P2PKH hoặc multisig.")
            sender = store.load("public", ("wallet-" if kind == "p2pkh" else "multisig-") + values["sender"])
            utxos = service.backend.get_utxos(sender["address"])
            outpoint = values.get("outpoint")
            if not outpoint:
                raise LabError("Chọn rõ một UTXO txid:vout trước khi tạo giao dịch.")
            utxos = [u for u in utxos if f"{u.txid}:{u.vout}" == outpoint]
            spend_all = values.get("spend_all", False)
            absorb = values.get("absorb_dust", False)
            if type(spend_all) is not bool or type(absorb) is not bool:
                raise LabError("spend_all/absorb_dust cần boolean.")
            draft = build(network, utxos, sender["address"], values["recipient"],
                          None if spend_all else values.get("amount"), values.get("rate", 2),
                          sender.get("redeem_script_hex"), spend_all, absorb)
            service.validate_funding(draft)
            store.save("drafts", draft["draft_id"], draft, exclusive=True)
            draft_id = draft["draft_id"]
        elif action == "import_draft":
            draft = values["document"]
            validate_draft(draft, network)
            service.validate_funding(draft)
            draft_id = draft["draft_id"]
            if store.path("drafts", draft_id).exists():
                if store.load("drafts", draft_id) != draft:
                    raise LabError("Draft ID đã tồn tại với dữ liệu khác.")
            else:
                store.save("drafts", draft_id, draft, exclusive=True)
        elif action == "lookup":
            txid = values["txid"]
            result = dict(status=service.backend.get_status(txid),
                          transaction=service.backend.get_transaction(txid),
                          explorer_url=service.config.explorer(txid) if network.startswith("testnet") else None)
        elif action == "select":
            if not draft_id:
                raise LabError("Hãy chọn draft.")
        else:
            if not draft_id:
                raise LabError("Hãy chọn một giao dịch trước.")
            current = self.detail(service, draft_id)
            draft, signed = current["draft"], current["signed"]
            if action in ("sign", "combine", "import_partial") and current["history"]:
                raise LabError("Giao dịch đã có lịch sử broadcast; chỉ tra trạng thái, không ký/ghép lại.")
            if action == "sign":
                service.validate_funding(draft)
                scalar = load_key(store, values["signer"])
                if draft["script_type"] == "p2pkh":
                    signed = p2pkh.sign(draft, scalar, network)
                    store.save("signed", draft_id, signed)
                else:
                    partial = multisig.sign(draft, scalar, network)
                    self.save_partial(service, draft, partial)
                    result = dict(pubkey_hex=partial["pubkey_hex"], signed_count=len(self.partials(store, draft)))
            elif action == "import_partial":
                if draft["script_type"] != "p2sh":
                    raise LabError("Partial chỉ dùng cho multisig.")
                self.save_partial(service, draft, values["document"])
            elif action == "export_partial":
                pubkey = values["pubkey"]
                found = [p for p in current["partials"] if p["pubkey_hex"] == pubkey]
                if len(found) != 1:
                    raise LabError("Chưa có chữ ký cho public key này.")
                multisig.validate_partial(draft, found[0], network)
                result = dict(document=found[0], filename=f"{draft_id[:12]}-{pubkey[:12]}.partial.json")
            elif action == "combine":
                if draft["script_type"] != "p2sh":
                    raise LabError("Chỉ multisig cần ghép chữ ký.")
                signed = multisig.combine(draft, current["partials"], network)
                store.save("signed", draft_id, signed)
            elif action == "export_draft":
                result = dict(document=draft, filename=f"unsigned-{draft_id[:12]}.json")
            elif action == "missing":
                if draft["script_type"] != "p2sh" or len(current["partials"]) != 1:
                    raise LabError("Cần đúng một partial để thử tình huống thiếu chữ ký.")
                tx = decode(draft["unsigned_tx_hex"])
                tx.vin[0].script_sig = serialize(["OP_0", bytes.fromhex(current["partials"][0]["signature_hex"]),
                                                bytes.fromhex(draft["redeem_script_hex"])])
                result = dict(scenario=action, verification=verify(tx, UTXO(**draft["prevouts"][0]), True))
            else:
                if not signed:
                    raise LabError("Giao dịch chưa ký/finalize.")
                if action == "verify":
                    result = dict(scenario=action, verification=service.verify_signed(draft, signed, True))
                elif action == "tamper":
                    tx = decode(signed["raw_tx_hex"])
                    tx.vout[0] = replace(tx.vout[0], value=tx.vout[0].value - 1)
                    result = dict(scenario=action, verification=verify(tx, UTXO(**draft["prevouts"][0]), True))
                elif action == "broadcast_preview":
                    if network == "offline":
                        raise LabError("OFFLINE_TEST không có broadcast.")
                    if not service.verify_signed(draft, signed)["ok"]:
                        raise LabError("Script không hợp lệ.")
                    result = dict(network=network, txid=signed["txid"], inputs=draft["prevouts"],
                                  outputs=draft["outputs"], fee_sat=draft["fee_sat"], vsize=signed["vsize"],
                                  fee_rate_actual=signed["fee_rate_actual"], warnings=draft["warnings"],
                                  confirmation_token=service.confirmation_token(signed))
                elif action == "broadcast":
                    result = service.broadcast(draft, signed, values.get("confirmation", ""))
                elif action == "status":
                    status = service.refresh(signed["txid"]) if current["history"] else service.backend.get_status(signed["txid"])
                    actual = service.backend.get_transaction(signed["txid"])
                    result = dict(status=status, transaction=actual,
                                  recipient_matches=actual["outputs"][0]["value_sat"] == draft["outputs"][0]["value_sat"]
                                  and actual["outputs"][0]["script_pubkey_hex"] == draft["outputs"][0]["script_pubkey_hex"])
                elif action == "evidence":
                    verified = service.verify_signed(draft, signed)
                    if not verified["ok"]:
                        raise LabError("Không xuất bằng chứng thành công cho giao dịch verify thất bại.")
                    public_signed = dict(signed, verification=verified)
                    result = dict(document=export_evidence(service.config, draft, public_signed, current["history"]),
                                  filename=f"{network}-{draft_id[:12]}-evidence.json")
                else:
                    raise LabError("Thao tác không được hỗ trợ.")
        return dict(state=self.snapshot(network, draft_id), result=result)
