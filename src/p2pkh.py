from btclib.key import PrvKeyData
from btclib.script import ScriptPubKey
from btclib.script.script import serialize
from btclib.script.sig_hash import legacy
from ecc import dsa
from .models import LabError
from .transaction import validate_draft, signed_metrics
from .script_engine import verify


def sign(draft, scalar, network):
    tx, u = validate_draft(draft, network)
    key = PrvKeyData(scalar, "testnet")
    if draft["script_type"] != "p2pkh" or ScriptPubKey.p2pkh(key.pub).script.hex() != u.script_pubkey_hex:
        raise LabError("Khóa ký không khớp P2PKH prevout.")
    sighash = legacy(bytes.fromhex(u.script_pubkey_hex), tx, 0, 1)
    signature = dsa.sign_(sighash, scalar, lower_s=True).serialize() + b"\x01"
    tx.vin[0].script_sig = serialize([signature, key.pub.sec])
    result = verify(tx, u)
    if not result["ok"]:
        raise LabError("P2PKH verify không thành công.")
    return dict(**signed_metrics(draft, tx), verification=result, sighash_hex=sighash.hex())
