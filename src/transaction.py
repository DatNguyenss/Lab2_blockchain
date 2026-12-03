"""Legacy, một input, integer satoshi, draft bất biến SIGHASH_ALL."""
import hashlib
import json
from datetime import datetime
from btclib.tx import Tx, TxIn, TxOut, OutPoint
from btclib.script.script import parse
from btclib.script import ScriptPubKey

from .config import MAX_FEE, MAX_RATE, MAX_MONEY
from .models import LabError, UTXO, integer, hex_bytes, now
from .wallet import address_script, multisig_info


def dust(script):
    return 546 if len(script) == 25 else 540


def decode(raw_hex):
    try:
        raw = hex_bytes(raw_hex, "raw transaction")
        tx = Tx.parse(raw)
        if tx.serialize(True) != raw:
            raise ValueError()
        return tx
    except (ValueError, TypeError, IndexError) as exc:
        raise LabError("Raw transaction không hợp lệ hoặc có bytes thừa.") from exc


def transaction_summary(raw_hex, network):
    tx = decode(raw_hex)
    outputs = []
    for index, out in enumerate(tx.vout):
        try:
            address = ScriptPubKey(out.script_pub_key.script, "testnet").address
        except ValueError:
            address = None
        outputs.append(dict(vout=index, value_sat=out.value,
                            script_pubkey_hex=out.script_pub_key.script.hex(), address=address))
    return dict(network=network, txid=tx.id.hex(), size=tx.size, vsize=tx.vsize,
                inputs=[dict(txid=i.prev_out.tx_id.hex(), vout=i.prev_out.vout,
                             script_sig_hex=i.script_sig.hex()) for i in tx.vin], outputs=outputs)


def prevout_from_raw(network, txid, vout, raw_hex, confirmed=True, block_height=None):
    tx = decode(raw_hex)
    integer(vout, "vout", 0, len(tx.vout) - 1)
    if tx.id.hex() != txid:
        raise LabError("TXID không khớp raw prev transaction.")
    if tx.is_coinbase:
        raise LabError("MVP không dùng coinbase trực tiếp; funding qua ví node/faucet.")
    out = tx.vout[vout]
    return UTXO(network, txid, vout, out.value, out.script_pub_key.script.hex(), confirmed, block_height)


def check_prevout(backend, utxo):
    actual = prevout_from_raw(backend.network, utxo.txid, utxo.vout,
                             backend.get_transaction_hex(utxo.txid), utxo.confirmed, utxo.block_height)
    if actual != utxo or utxo.network != backend.network:
        raise LabError("Metadata prevout khác raw transaction/network.")
    return actual


def draft_id(draft):
    payload = {k: v for k, v in draft.items() if k != "draft_id"}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=True).encode()).hexdigest()


def build(network, utxos, sender_address, recipient, amount_sat=None, fee_rate=2,
          redeem_script_hex=None, spend_all=False, absorb_dust=False):
    if len(utxos) != 1:
        raise LabError("MVP cần đúng một UTXO; không hỗ trợ input trùng/nhiều input.")
    u = utxos[0]
    if u.network != network or not u.confirmed:
        raise LabError("Cần UTXO confirmed đúng network.")
    sender = address_script(sender_address)
    dest = address_script(recipient)
    if sender.hex() != u.script_pubkey_hex:
        raise LabError("Prevout không khóa tới sender.")
    integer(fee_rate, "fee_rate", 1, MAX_RATE)
    kind = "p2sh" if redeem_script_hex else "p2pkh"
    if (kind == "p2pkh" and len(sender) != 25) or (kind == "p2sh" and len(sender) != 23):
        raise LabError("Loại script sender không khớp.")
    estimate = 10 + (149 if kind == "p2pkh" else 266) + 8 + 1 + len(dest)
    if not spend_all:
        estimate += 8 + 1 + len(sender)
    target_fee = estimate * fee_rate
    if spend_all:
        if amount_sat is not None:
            raise LabError("spend-all không đi cùng amount.")
        amount_sat = u.value_sat - target_fee
    integer(amount_sat, "amount_sat", dust(dest), MAX_MONEY)
    change = u.value_sat - amount_sat - target_fee
    if change < 0:
        raise LabError("Không đủ tiền cho amount và fee.")
    warnings = []
    outputs = [dict(address=recipient, value_sat=amount_sat, script_pubkey_hex=dest.hex(), is_change=False)]
    if change:
        if change < dust(sender):
            if not absorb_dust:
                raise LabError("Change dưới dust; dùng spend-all hoặc chủ động --absorb-dust.")
            warnings.append(f"Đã đồng ý cộng change dust {change} sat vào fee.")
        else:
            outputs.append(dict(address=sender_address, value_sat=change, script_pubkey_hex=sender.hex(), is_change=True))
    fee = u.value_sat - sum(o["value_sat"] for o in outputs)
    if fee > MAX_FEE:
        raise LabError("Fee vượt giới hạn cấu hình.")
    if fee * 10 > u.value_sat:
        warnings.append("Phí lớn hơn 10% giá trị input; kiểm tra trước khi ký.")
    tx = Tx(1, 0, [TxIn(OutPoint(u.txid, u.vout), b"", 0xffffffff)],
            [TxOut(o["value_sat"], o["script_pubkey_hex"]) for o in outputs])
    draft = dict(schema_version=1, network=network, script_type=kind, prevouts=[u.to_dict()],
                 sender_address=sender_address, outputs=outputs, unsigned_tx_hex=tx.serialize(False).hex(),
                 fee_sat=fee, fee_rate_target=fee_rate, sighash_type=1,
                 redeem_script_hex=redeem_script_hex, estimated_vsize=estimate,
                 warnings=warnings, created_at=now())
    draft["draft_id"] = draft_id(draft)
    validate_draft(draft, network)
    return draft


def validate_draft(draft, network):
    try:
        expected = {"schema_version", "network", "script_type", "prevouts", "sender_address", "outputs",
                    "unsigned_tx_hex", "fee_sat", "fee_rate_target", "sighash_type", "redeem_script_hex",
                    "estimated_vsize", "warnings", "created_at", "draft_id"}
        if not isinstance(draft, dict) or set(draft) != expected:
            raise LabError("Draft sai schema hoặc có trường lạ.")
        if type(draft["schema_version"]) is not int or draft["schema_version"] != 1 or draft["network"] != network or type(draft["sighash_type"]) is not int or draft["sighash_type"] != 1:
            raise LabError("Draft sai schema/network/sighash.")
        if not isinstance(draft["created_at"], str) or datetime.fromisoformat(draft["created_at"]).tzinfo is None:
            raise LabError("Timestamp cần ISO 8601 có timezone.")
        integer(draft["estimated_vsize"], "estimated_vsize", 1, 1000)
        if not isinstance(draft["warnings"], list) or any(not isinstance(w, str) for w in draft["warnings"]):
            raise LabError("Warnings sai schema.")
        if draft["draft_id"] != draft_id(draft):
            raise LabError("Draft đã thay đổi; cần tạo và ký lại.")
        if len(draft["prevouts"]) != 1:
            raise LabError("Chỉ hỗ trợ một input.")
        u = UTXO(**draft["prevouts"][0])
        tx = decode(draft["unsigned_tx_hex"])
        sender = address_script(draft["sender_address"])
        if u.network != network or not u.confirmed or u.script_pubkey_hex != sender.hex():
            raise LabError("Sai prevout/sender/network hoặc chưa confirmed.")
        if tx.version != 1 or tx.lock_time != 0 or len(tx.vin) != 1 or tx.is_segwit:
            raise LabError("Cấu trúc unsigned transaction ngoài phạm vi.")
        vin = tx.vin[0]
        if vin.prev_out.tx_id.hex() != u.txid or vin.prev_out.vout != u.vout or vin.script_sig or vin.sequence != 0xffffffff:
            raise LabError("Unsigned transaction không khớp prevout.")
        if len(tx.vout) != len(draft["outputs"]) or len(tx.vout) not in (1, 2):
            raise LabError("Sai số output.")
        for index, (out, meta) in enumerate(zip(tx.vout, draft["outputs"])):
            if set(meta) != {"address", "value_sat", "script_pubkey_hex", "is_change"}:
                raise LabError("Output metadata sai schema.")
            script = address_script(meta["address"])
            integer(meta["value_sat"], "output", dust(script))
            if type(meta["is_change"]) is not bool or meta["is_change"] != (index == 1):
                raise LabError("Sai nhãn change.")
            if index == 1 and script != sender:
                raise LabError("Change phải trả về sender được kiểm soát.")
            if out.value != meta["value_sat"] or out.script_pub_key.script != script or script.hex() != meta["script_pubkey_hex"]:
                raise LabError("Output metadata không khớp unsigned transaction.")
        fee = u.value_sat - sum(o.value for o in tx.vout)
        integer(draft["fee_sat"], "fee_sat", 1, MAX_FEE)
        integer(draft["fee_rate_target"], "fee_rate", 1, MAX_RATE)
        if fee != draft["fee_sat"]:
            raise LabError("Sai fee/conservation.")
        if draft["script_type"] == "p2sh":
            commands = parse(hex_bytes(draft["redeem_script_hex"]))
            if len(commands) != 5 or commands[0] != "OP_2" or commands[3:] != ["OP_2", "OP_CHECKMULTISIG"]:
                raise LabError("RedeemScript phải là 2-of-2 nén.")
            info = multisig_info(commands[1].lower(), commands[2].lower(), network)
            if info["script_pubkey_hex"] != u.script_pubkey_hex or info["redeem_script_hex"] != draft["redeem_script_hex"]:
                raise LabError("RedeemScript không khớp prevout.")
        elif draft["script_type"] != "p2pkh" or len(sender) != 25 or draft["redeem_script_hex"] is not None:
            raise LabError("Sai loại script.")
        return tx, u
    except (KeyError, TypeError, IndexError) as exc:
        raise LabError("Draft thiếu trường/sai kiểu.") from exc


def signed_metrics(draft, tx):
    fee = draft["fee_sat"]
    if fee < tx.vsize * draft["fee_rate_target"] or fee > MAX_FEE or fee > tx.vsize * MAX_RATE:
        raise LabError("Actual fee rate ngoài giới hạn; rebuild rồi ký lại.")
    return dict(schema_version=1, network=draft["network"], draft_id=draft["draft_id"],
                txid=tx.id.hex(), raw_tx_hex=tx.serialize(False).hex(), fee_sat=fee,
                size_bytes=tx.size, vsize=tx.vsize, fee_rate_actual=f"{fee}/{tx.vsize} sat/vB")


def validate_signed(draft, signed, network):
    unsigned, _ = validate_draft(draft, network)
    if signed.get("network") != network or signed.get("draft_id") != draft["draft_id"]:
        raise LabError("Signed transaction khác draft/network.")
    tx = decode(signed["raw_tx_hex"])
    stripped = decode(signed["raw_tx_hex"])
    for vin in stripped.vin:
        vin.script_sig = b""
    if stripped.serialize(True) != unsigned.serialize(True) or tx.id.hex() != signed["txid"]:
        raise LabError("Signed transaction đã đổi input/output hoặc TXID.")
    metrics = signed_metrics(draft, tx)
    for field in ("fee_sat", "vsize", "size_bytes"):
        if signed.get(field) != metrics[field]:
            raise LabError("Signed metrics không khớp.")
    return tx
