import secrets
from btclib import b58
from btclib.hashes import hash160
from btclib.key import PrvKeyData, PubKeyData
from btclib.script import ScriptPubKey
from btclib.script.script import serialize, parse
from ecc.curves import secp256k1

from .models import LabError, now
from .storage import alias_name


def valid_pubkey(public_hex):
    try:
        key = PubKeyData(bytes.fromhex(public_hex), "testnet")
        key.point_var  # Validate curve membership, not just length/prefix.
        if not key.is_compressed:
            raise ValueError()
        return key
    except (ValueError, TypeError) as exc:
        raise LabError("Public key nén secp256k1 không hợp lệ.") from exc


def address_script(address):
    try:
        kind, _, net = b58.h160_from_address(address)
        if net == "mainnet" or kind not in ("p2pkh", "p2sh"):
            raise ValueError()
        return ScriptPubKey.from_address(address).script
    except (ValueError, TypeError) as exc:
        raise LabError("Cần địa chỉ legacy testnet P2PKH/P2SH, checksum đúng; không mainnet.") from exc


def asm(script_hex):
    return " ".join(str(x) for x in parse(bytes.fromhex(script_hex)))


def public_info(public_hex, network, alias="external"):
    key = valid_pubkey(public_hex)
    spk = ScriptPubKey.p2pkh(key)
    return dict(schema_version=1, network=network, alias=alias,
                public_key_hex=key.sec.hex(), pubkey_hash_hex=hash160(key.sec).hex(),
                address=spk.address, script_pubkey_hex=spk.script.hex(),
                script_asm=asm(spk.script.hex()), created_at=now())


def create_wallet(store, alias):
    alias_name(alias)
    if store.path("public", "wallet-" + alias).exists() or store.path("secrets", alias).exists():
        raise LabError("Alias đã tồn tại; không sinh lại/ghi đè khóa.")
    scalar = secrets.randbelow(secp256k1.n - 1) + 1
    key = PrvKeyData(scalar, "testnet")
    info = public_info(key.pub.sec.hex(), store.config.network, alias)
    store.save("secrets", alias, dict(schema_version=1, network=store.config.network,
               wif=b58.wif_from_prv_key(scalar, "testnet")), exclusive=True)
    store.save("public", "wallet-" + alias, info, exclusive=True)
    return info


def load_key(store, alias):
    try:
        key = b58.prv_key_data_from_wif(store.load("secrets", alias)["wif"])
        if key.network == "mainnet":
            raise ValueError()
        public = store.load("public", "wallet-" + alias)
        if key.pub.sec.hex() != public["public_key_hex"]:
            raise ValueError()
        return key.q
    except (ValueError, KeyError, TypeError) as exc:
        raise LabError("Khóa local lỗi/không khớp hoặc sai mạng; không in secret.") from exc


def multisig_info(public_a, public_b, network, alias="vault"):
    a, b = valid_pubkey(public_a), valid_pubkey(public_b)
    if a.sec == b.sec:
        raise LabError("2-of-2 cần hai public key khác nhau.")
    redeem = serialize(["OP_2", a.sec, b.sec, "OP_2", "OP_CHECKMULTISIG"])
    spk = ScriptPubKey.p2sh(redeem, "testnet")
    return dict(schema_version=1, network=network, alias=alias,
                ordered_public_keys=[a.sec.hex(), b.sec.hex()], redeem_script_hex=redeem.hex(),
                script_hash_hex=hash160(redeem).hex(), address=spk.address,
                script_pubkey_hex=spk.script.hex(), script_asm=asm(spk.script.hex()),
                redeem_asm=asm(redeem.hex()))
