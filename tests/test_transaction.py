import copy
from dataclasses import replace
import hashlib
import pytest
from src.models import LabError, UTXO
from src.transaction import build, decode, prevout_from_raw, check_prevout, validate_draft, signed_metrics, dust
from src import p2pkh
from src.config import MAX_FEE


def make(lab, **kwargs):
    values = dict(network="offline", utxos=[lab["u"]], sender_address=lab["a"]["address"],
                  recipient=lab["b"]["address"], amount_sat=60000)
    values.update(kwargs)
    return build(**values)


@pytest.mark.parametrize("amount", [0, -1, 1.1, True, None, 21_000_000*100_000_000+1])
def test_invalid_amount(lab, amount):
    with pytest.raises(LabError): make(lab, amount_sat=amount)


@pytest.mark.parametrize("rate", [0, -1, 1.5, True, 101])
def test_invalid_fee_rate(lab, rate):
    with pytest.raises(LabError): make(lab, fee_rate=rate)


def test_fee_conservation_and_manual_example(lab):
    tx = decode(lab["d"]["unsigned_tx_hex"])
    assert lab["u"].value_sat == sum(o.value for o in tx.vout) + lab["d"]["fee_sat"]
    assert 100000 - (60000 + 39000) == 1000  # Arithmetic example, not public result.
    tx.vout[1] = replace(tx.vout[1], value=39000)
    assert lab["u"].value_sat - sum(o.value for o in tx.vout) == 1000


def test_insufficient(lab):
    with pytest.raises(LabError): make(lab, amount_sat=100000)


def test_dust_change_optin(lab):
    # P2PKH estimate = 227 bytes, fee 454 sat, remainder = 100 sat.
    with pytest.raises(LabError): make(lab, amount_sat=99446)
    draft = make(lab, amount_sat=99446, absorb_dust=True)
    assert len(draft["outputs"]) == 1
    assert draft["fee_sat"] == 554
    assert draft["warnings"]
    assert dust(bytes.fromhex(lab["m"]["script_pubkey_hex"])) == 540


def test_spend_all(lab):
    draft = make(lab, amount_sat=None, spend_all=True)
    assert len(draft["outputs"]) == 1
    assert draft["outputs"][0]["value_sat"] + draft["fee_sat"] == lab["u"].value_sat
    with pytest.raises(LabError): make(lab, spend_all=True)


@pytest.mark.parametrize("utxos", [[], ["duplicate", "duplicate"]])
def test_input_count(lab, utxos):
    with pytest.raises(LabError): make(lab, utxos=utxos)


def test_wrong_network_sender_unconfirmed(lab):
    for u in [replace(lab["u"], network="testnet4"), replace(lab["u"], confirmed=False)]:
        with pytest.raises(LabError): make(lab, utxos=[u])
    with pytest.raises(LabError): make(lab, sender_address=lab["b"]["address"])


def test_roundtrip_byte_order(lab):
    raw = lab["backend"].get_transaction_hex(lab["u"].txid)
    binary = bytes.fromhex(raw)
    expected = hashlib.sha256(hashlib.sha256(binary).digest()).digest()[::-1].hex()
    tx = decode(raw)
    assert tx.id.hex() == expected == lab["u"].txid
    assert tx.serialize(False).hex() == raw
    assert decode(lab["d"]["unsigned_tx_hex"]).vin[0].prev_out.tx_id.hex() == expected
    with pytest.raises(LabError): decode(raw + "00")
    summary = lab["backend"].get_transaction(lab["u"].txid)
    assert summary["outputs"][0]["address"] == lab["a"]["address"]
    assert summary["outputs"][0]["value_sat"] == 100000


def test_prevout_invalid(lab):
    u = lab["u"]
    raw = lab["backend"].get_transaction_hex(u.txid)
    for txid, vout in [("00"*32, 0), (u.txid, 1), (u.txid, -1)]:
        with pytest.raises(LabError): prevout_from_raw("offline", txid, vout, raw)
    for changed in [replace(u, value_sat=99999), replace(u, script_pubkey_hex=lab["b"]["script_pubkey_hex"])]:
        with pytest.raises(LabError): check_prevout(lab["backend"], changed)


def test_actual_fee_too_low(lab):
    draft = copy.deepcopy(lab["d"])
    draft["fee_rate_target"] = 100
    tx = decode(p2pkh.sign(lab["d"], 1, "offline")["raw_tx_hex"])
    with pytest.raises(LabError): signed_metrics(draft, tx)


def test_max_fee(lab):
    u = replace(lab["u"], value_sat=1_000_000)
    # Fee for conservative two output transaction at max rate is under MAX_FEE;
    # enforce max on imported draft and signed bytes too.
    draft = make(lab, utxos=[u], amount_sat=60000)
    draft["fee_sat"] = MAX_FEE+1
    from src.transaction import draft_id
    draft["draft_id"] = draft_id(draft)
    with pytest.raises(LabError): validate_draft(draft, "offline")


@pytest.mark.parametrize("field,value", [("value_sat", True), ("vout", -1), ("txid", "bad"), ("confirmed", 1), ("value_sat", 0)])
def test_model_bounds(lab, field, value):
    data = lab["u"].to_dict()
    data[field] = value
    with pytest.raises(LabError): UTXO(**data)
