import copy
from dataclasses import replace
import pytest
from btclib.script.script import serialize
from src import multisig
from src.models import LabError
from src.transaction import decode, validate_draft, draft_id
from src.script_engine import verify


def parts(lab):
    return multisig.sign(lab["dm"], 1, "offline"), multisig.sign(lab["dm"], 2, "offline")


def test_correct_and_reverse_signing_order(lab):
    a, b = parts(lab)
    signed = multisig.combine(lab["dm"], [b, a], "offline")
    assert signed["verification"]["ok"]
    result = verify(decode(signed["raw_tx_hex"]), lab["um"], True)
    assert result["ok"]
    assert "redeemScript" in {s["phase"] for s in result["trace"]}


@pytest.mark.parametrize("scenario", ["zero", "only_a", "only_b", "wrong_b", "duplicate_a", "reversed", "wrong_redeem", "no_dummy", "nonempty_dummy", "tamper"])
def test_real_p2sh_verifier_rejects(lab, scenario):
    a, b = parts(lab)
    sa, sb = bytes.fromhex(a["signature_hex"]), bytes.fromhex(b["signature_hex"])
    redeem = bytes.fromhex(lab["m"]["redeem_script_hex"])
    pushes = ["OP_0", sa, sb, redeem]
    tx = decode(lab["dm"]["unsigned_tx_hex"])
    if scenario == "zero": pushes = ["OP_0", redeem]
    if scenario == "only_a": pushes = ["OP_0", sa, redeem]
    if scenario == "only_b": pushes = ["OP_0", sb, redeem]
    if scenario == "wrong_b": pushes = ["OP_0", sa, b"\x30\x01\x00\x01", redeem]
    if scenario == "duplicate_a": pushes = ["OP_0", sa, sa, redeem]
    if scenario == "reversed": pushes = ["OP_0", sb, sa, redeem]
    if scenario == "wrong_redeem": pushes[-1] = redeem[:-1] + b"\xac"
    if scenario == "no_dummy": pushes = [sa, sb, redeem]
    if scenario == "nonempty_dummy": pushes[0] = b"\x01"
    tx.vin[0].script_sig = serialize(pushes)
    if scenario == "tamper": tx.vout[0] = replace(tx.vout[0], value=59000)
    assert not verify(tx, lab["um"])["ok"]


@pytest.mark.parametrize("count", [0, 1])
def test_incomplete_finalize(lab, count):
    a, _ = parts(lab)
    with pytest.raises(LabError):
        multisig.combine(lab["dm"], [a]*count, "offline")


def test_duplicate_signer(lab):
    a, _ = parts(lab)
    with pytest.raises(LabError):
        multisig.combine(lab["dm"], [a, a], "offline")


@pytest.mark.parametrize("field,value", [("draft_id", "00"*32), ("pubkey_hex", "02"+"00"*32), ("input_index", 1), ("signature_hex", "30010001"), ("network", "testnet4"), ("sighash_type", 2)])
def test_partial_binding(lab, field, value):
    a, b = parts(lab)
    a[field] = value
    with pytest.raises(LabError):
        multisig.combine(lab["dm"], [a, b], "offline")


def test_foreign_signer(lab):
    with pytest.raises(LabError):
        multisig.sign(lab["dm"], 3, "offline")


def test_unsigned_tamper(lab):
    draft = copy.deepcopy(lab["dm"])
    draft["outputs"][0]["value_sat"] -= 1
    with pytest.raises(LabError): validate_draft(draft, "offline")
    draft["draft_id"] = draft_id(draft)
    with pytest.raises(LabError): validate_draft(draft, "offline")
