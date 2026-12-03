"""Opt-in: thay đổi duy nhất chain regtest của node localhost do sinh viên chỉ định."""
import os
import uuid
from urllib.parse import quote
from dataclasses import replace
import pytest
from btclib.tx import TxOut
from btclib.script.script import serialize
from src.config import Config
from src.backends.regtest import RegtestBackend, btc_to_sat
from src.storage import Store
from src.wallet import create_wallet, load_key, multisig_info
from src.transaction import build, decode
from src import p2pkh, multisig

pytestmark = pytest.mark.regtest


@pytest.mark.parametrize("kind", ["p2pkh", "multisig"])
def test_core_accept_reject_and_spent(tmp_path, kind):
    if os.environ.get("LAB_REGTEST") != "1":
        pytest.skip("Chưa bật LAB_REGTEST=1 và node Bitcoin Core regtest localhost.")
    config = Config("regtest", tmp_path)
    backend = RegtestBackend(config)  # Missing/wrong node is failure when opted in.
    name = "lab02-" + uuid.uuid4().hex[:12]
    backend.rpc("createwallet", name)
    backend.url = backend.url.rstrip("/") + "/wallet/" + quote(name)
    mining = backend.rpc("getnewaddress")
    backend.rpc("generatetoaddress", 101, mining)
    store = Store(config)
    a, b = create_wallet(store, "a"), create_wallet(store, "b")
    vault = multisig_info(a["public_key_hex"], b["public_key_hex"], "regtest")
    sender = a if kind == "p2pkh" else vault
    backend.rpc("sendtoaddress", sender["address"], "0.00100000")
    backend.rpc("generatetoaddress", 1, mining)
    u = backend.get_utxos(sender["address"])[0]
    d = build("regtest", [u], sender["address"], b["address"], 60000,
              redeem_script_hex=sender.get("redeem_script_hex"))
    if kind == "p2pkh":
        signed = p2pkh.sign(d, load_key(store,"a"), "regtest")
    else:
        pa = multisig.sign(d,load_key(store,"a"),"regtest")
        pb = multisig.sign(d,load_key(store,"b"),"regtest")
        signed = multisig.combine(d,[pb,pa],"regtest")
        tx = decode(d["unsigned_tx_hex"])
        redeem = bytes.fromhex(vault["redeem_script_hex"])
        tx.vin[0].script_sig = serialize(["OP_0",bytes.fromhex(pa["signature_hex"]),redeem])
        assert not backend.rpc("testmempoolaccept", [tx.serialize(False).hex()])[0]["allowed"]
        tx.vin[0].script_sig = serialize([b"\x01",bytes.fromhex(pa["signature_hex"]),bytes.fromhex(pb["signature_hex"]),redeem])
        assert not backend.rpc("testmempoolaccept", [tx.serialize(False).hex()])[0]["allowed"]
    excess = decode(signed["raw_tx_hex"])
    excess.vout[0] = TxOut(u.value_sat+1, b["script_pubkey_hex"])
    assert not backend.rpc("testmempoolaccept", [excess.serialize(False).hex()])[0]["allowed"]
    assert backend.rpc("testmempoolaccept", [signed["raw_tx_hex"]])[0]["allowed"]
    assert backend.broadcast(signed["raw_tx_hex"]) == signed["txid"]
    backend.rpc("generatetoaddress", 1, mining)
    assert backend.rpc("gettxout", u.txid,u.vout) is None
    recipient = backend.rpc("gettxout", signed["txid"],0)
    assert recipient["scriptPubKey"]["hex"] == b["script_pubkey_hex"]
    assert btc_to_sat(recipient["value"]) == 60000
    assert not backend.rpc("testmempoolaccept", [signed["raw_tx_hex"]])[0]["allowed"]
    backend.rpc("unloadwallet", name)
