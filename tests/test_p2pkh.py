from dataclasses import replace
import pytest
from btclib.script.script import serialize, parse
from btclib.script.sig_hash import legacy
from ecc import dsa
from src import p2pkh
from src.models import LabError
from src.transaction import decode
from src.script_engine import verify


def test_valid_and_trace(lab):
    signed = p2pkh.sign(lab["d"], 1, "offline")
    tx = decode(signed["raw_tx_hex"])
    result = verify(tx, lab["u"], True)
    assert result["ok"]
    assert any(s["opcode"] == "OP_CHECKSIG" for s in result["trace"])
    assert {s["phase"] for s in result["trace"]} == {"scriptSig", "scriptPubKey"}
    assert signed["fee_sat"] >= signed["vsize"] * 2


@pytest.mark.parametrize("scenario", ["wrong_pubkey", "wrong_signature", "tamper_amount", "tamper_recipient", "corrupt_der"])
def test_real_verifier_rejects(lab, scenario):
    signed = p2pkh.sign(lab["d"], 1, "offline")
    tx = decode(signed["raw_tx_hex"])
    pushes = parse(tx.vin[0].script_sig)
    sig, pub = [bytes.fromhex(x) for x in pushes]
    if scenario == "wrong_pubkey":
        tx.vin[0].script_sig = serialize([sig, bytes.fromhex(lab["b"]["public_key_hex"])])
    elif scenario == "wrong_signature":
        h = legacy(bytes.fromhex(lab["u"].script_pubkey_hex), tx, 0, 1)
        tx.vin[0].script_sig = serialize([dsa.sign_(h, 2).serialize() + b"\x01", pub])
    elif scenario == "tamper_amount":
        tx.vout[0] = replace(tx.vout[0], value=59000)
    elif scenario == "tamper_recipient":
        from btclib.tx import TxOut
        tx.vout[0] = TxOut(60000, lab["c"]["script_pubkey_hex"])
    else:
        tx.vin[0].script_sig = serialize([b"\x30\x01\x00\x01", pub])
    assert not verify(tx, lab["u"])["ok"]


def test_wrong_key_precheck(lab):
    with pytest.raises(LabError):
        p2pkh.sign(lab["d"], 2, "offline")
