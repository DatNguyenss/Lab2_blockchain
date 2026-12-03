from btclib.key import PrvKeyData
from btclib.script.script import parse, serialize
from btclib.script.sig_hash import legacy
from ecc import dsa
from .models import LabError, hex_bytes
from .transaction import validate_draft, signed_metrics
from .script_engine import verify


def public_keys(draft):
    commands = parse(bytes.fromhex(draft["redeem_script_hex"]))
    return [commands[1].lower(), commands[2].lower()]


def sign(draft, scalar, network):
    tx, _ = validate_draft(draft, network)
    if draft["script_type"] != "p2sh":
        raise LabError("Cần draft multisig.")
    public = PrvKeyData(scalar, "testnet").pub.sec.hex()
    if public not in public_keys(draft):
        raise LabError("Signer không thuộc redeemScript.")
    sighash = legacy(bytes.fromhex(draft["redeem_script_hex"]), tx, 0, 1)
    signature = dsa.sign_(sighash, scalar, lower_s=True).serialize() + b"\x01"
    return dict(schema_version=1, network=network, draft_id=draft["draft_id"], input_index=0,
                pubkey_hex=public, signature_hex=signature.hex(), sighash_hex=sighash.hex(), sighash_type=1)


def validate_partial(draft, partial, network):
    tx, _ = validate_draft(draft, network)
    try:
        fields = {"schema_version", "network", "draft_id", "input_index", "pubkey_hex", "signature_hex", "sighash_hex", "sighash_type"}
        if set(partial) != fields or type(partial["schema_version"]) is not int or partial["schema_version"] != 1 or partial["network"] != network or partial["draft_id"] != draft["draft_id"]:
            raise LabError("Partial signature sai schema/network/draft.")
        if type(partial["input_index"]) is not int or partial["input_index"] != 0 or type(partial["sighash_type"]) is not int or partial["sighash_type"] != 1:
            raise LabError("Partial sai input/sighash type.")
        if partial["pubkey_hex"] not in public_keys(draft):
            raise LabError("Signer không thuộc redeemScript.")
        sighash = legacy(bytes.fromhex(draft["redeem_script_hex"]), tx, 0, 1)
        signature = hex_bytes(partial["signature_hex"])
        if not signature or signature[-1] != 1 or partial["sighash_hex"] != sighash.hex():
            raise LabError("Partial không gắn đúng sighash.")
        if not dsa.verify_(sighash, bytes.fromhex(partial["pubkey_hex"]), signature[:-1]):
            raise LabError("Chữ ký partial không hợp lệ về mật mã.")
        return signature
    except (KeyError, TypeError, IndexError) as exc:
        raise LabError("Partial signature sai định dạng.") from exc


def combine(draft, partials, network):
    tx, u = validate_draft(draft, network)
    if len(partials) != 2:
        raise LabError("Cần đủ hai chữ ký; 0/2 hoặc 1/2 không thể finalize.")
    signatures = {}
    for partial in partials:
        sig = validate_partial(draft, partial, network)
        pub = partial["pubkey_hex"]
        if pub in signatures:
            raise LabError("Duplicate signer không thay thế chữ ký thứ hai.")
        signatures[pub] = sig
    ordered = [signatures[k] for k in public_keys(draft)]
    tx.vin[0].script_sig = serialize(["OP_0", *ordered, bytes.fromhex(draft["redeem_script_hex"])])
    result = verify(tx, u)
    if not result["ok"]:
        raise LabError("P2SH verify thất bại.")
    return dict(**signed_metrics(draft, tx), verification=result)
