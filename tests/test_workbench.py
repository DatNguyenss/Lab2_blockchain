import copy
from dataclasses import replace
from unittest.mock import Mock

import pytest

from src.backends.offline import fixture_transaction
from src.models import LabError, BroadcastUnknown
from src.service import LabService
from src.transaction import prevout_from_raw, transaction_summary
from src.workbench import Workbench


def prepare(work, network="offline", kind="p2pkh"):
    a = work.action("create_wallet", network, alias="a")["result"]
    b = work.action("create_wallet", network, alias="b")["result"]
    vault = work.action("create_vault", network, alias="v", pub_a=a["public_key_hex"], pub_b=b["public_key_hex"])["result"]
    return a, b, vault


def make_draft(work, a, b, vault, kind="p2pkh", network="offline"):
    sender = a if kind == "p2pkh" else vault
    if network == "offline":
        utxo = work.action("fund", network, address=sender["address"])["result"][0]
    else:
        utxo = work.action("utxos", network, address=sender["address"])["result"][0]
    state = work.action("build", network, kind=kind, sender="a" if kind == "p2pkh" else "v",
                        recipient=b["address"], amount=60000, rate=2,
                        outpoint=utxo["txid"]+":"+str(utxo["vout"]))["state"]
    return state["selected"]["draft"]["draft_id"]


@pytest.mark.parametrize("kind", ["p2pkh", "multisig"])
def test_persistent_workflow(tmp_path, kind):
    work = Workbench(tmp_path)
    a, b, vault = prepare(work)
    draft_id = make_draft(work, a, b, vault, kind)
    if kind == "multisig":
        work.action("sign", "offline", draft_id, signer="b")
        assert not work.action("missing", "offline", draft_id)["result"]["verification"]["ok"]
        with pytest.raises(LabError):
            work.action("combine", "offline", draft_id)
    work.action("sign", "offline", draft_id, signer="a")
    if kind == "multisig":
        work.action("combine", "offline", draft_id)
    reopened = Workbench(tmp_path)
    state = reopened.snapshot("offline", draft_id)
    assert state["selected"]["signed"]
    assert len(state["wallets"]) == 2 and len(state["vaults"]) == 1
    assert reopened.action("verify", "offline", draft_id)["result"]["verification"]["ok"]
    assert not reopened.action("tamper", "offline", draft_id)["result"]["verification"]["ok"]
    doc = reopened.action("evidence", "offline", draft_id)["result"]["document"]
    assert doc["status"] == "LOCAL_ONLY" and "raw_tx_hex" not in doc
    assert '"wif"' not in str(state)


def test_unsigned_and_partial_import_export(tmp_path):
    work = Workbench(tmp_path)
    a, b, vault = prepare(work)
    draft_id = make_draft(work, a, b, vault, "multisig")
    unsigned = work.action("export_draft", "offline", draft_id)["result"]["document"]
    work.action("import_draft", "offline", document=unsigned)
    bad = copy.deepcopy(unsigned)
    bad["outputs"][0]["value_sat"] -= 1
    with pytest.raises(LabError):
        work.action("import_draft", "offline", document=bad)
    work.action("sign", "offline", draft_id, signer="b")
    partial = work.action("export_partial", "offline", draft_id, pubkey=b["public_key_hex"])["result"]["document"]
    work.action("import_partial", "offline", draft_id, document=partial)
    assert len(work.snapshot("offline", draft_id)["selected"]["partials"]) == 1
    bad = dict(partial, signature_hex="30010001")
    with pytest.raises(LabError):
        work.action("import_partial", "offline", draft_id, document=bad)
    with pytest.raises(LabError):
        work.action("import_partial", "testnet4", draft_id, document=partial)


def test_network_isolation_and_funding_guards(tmp_path):
    work = Workbench(tmp_path)
    a, b, vault = prepare(work)
    assert not work.snapshot("testnet4")["wallets"]
    assert not work.snapshot("testnet4")["drafts"]
    with pytest.raises(LabError):
        work.action("create_wallet", "mainnet", alias="bad")
    with pytest.raises(LabError):
        work.action("fund", "testnet4", address=a["address"])
    with pytest.raises(LabError):
        work.action("build", "offline", kind="p2pkh", sender="a", recipient=b["address"], amount=60000)
    with pytest.raises(LabError):
        work.action("create_wallet", "offline", alias="a")


def public_work(tmp_path, kind):
    """True crypto + fake network boundary. Never performs a public POST."""
    backend = Mock(network="testnet4")
    work = Workbench(tmp_path, lambda cfg: LabService(cfg, backend))
    a, b, vault = prepare(work, "testnet4")
    sender = a if kind == "p2pkh" else vault
    funding = fixture_transaction(sender["address"])
    raw = funding.serialize(False).hex()
    utxo = prevout_from_raw("testnet4", funding.id.hex(), 0, raw)
    backend.get_utxos.return_value = [utxo]
    backend.get_transaction_hex.return_value = raw
    draft_id = make_draft(work, a, b, vault, kind, "testnet4")
    work.action("sign", "testnet4", draft_id, signer="a")
    if kind == "multisig":
        work.action("sign", "testnet4", draft_id, signer="b")
        work.action("combine", "testnet4", draft_id)
    return work, backend, draft_id


@pytest.mark.parametrize("kind", ["p2pkh", "multisig"])
def test_public_preview_cancel_accept_confirm_and_evidence(tmp_path, kind):
    work, backend, draft_id = public_work(tmp_path, kind)
    preview = work.action("broadcast_preview", "testnet4", draft_id)["result"]
    backend.broadcast.assert_not_called()
    assert preview["network"] == "testnet4" and preview["outputs"]
    with pytest.raises(LabError):
        work.action("broadcast", "testnet4", draft_id, confirmation="")
    backend.broadcast.assert_not_called()
    backend.broadcast.return_value = preview["txid"]
    record = work.action("broadcast", "testnet4", draft_id, confirmation=preview["confirmation_token"])["result"]
    assert record["status"] == "BROADCAST_ACCEPTED"
    current = work.snapshot("testnet4", draft_id)["selected"]
    backend.get_status.return_value = dict(status="CONFIRMED_TESTNET", confirmed=True, block_height=123, block_hash="ab"*32)
    backend.get_transaction.return_value = transaction_summary(current["signed"]["raw_tx_hex"], "testnet4")
    result = work.action("status", "testnet4", draft_id)["result"]
    assert result["recipient_matches"] and result["status"]["confirmed"]
    evidence = work.action("evidence", "testnet4", draft_id)["result"]["document"]
    assert evidence["status"] == "CONFIRMED_TESTNET" and evidence["raw_tx_hex"]
    assert evidence["broadcast"]["block_height"] == 123
    assert evidence["broadcast"]["block_hash"] == "ab"*32
    assert "wif" not in evidence
    with pytest.raises(LabError):
        work.action("sign", "testnet4", draft_id, signer="a")
    with pytest.raises(LabError):
        work.action("broadcast", "testnet4", draft_id, confirmation=preview["confirmation_token"])
    assert backend.broadcast.call_count == 1


def test_unknown_persisted_and_no_second_send(tmp_path):
    work, backend, draft_id = public_work(tmp_path, "p2pkh")
    preview = work.action("broadcast_preview", "testnet4", draft_id)["result"]
    backend.broadcast.side_effect = BroadcastUnknown("UNKNOWN")
    for _ in range(2):
        with pytest.raises(LabError):
            work.action("broadcast", "testnet4", draft_id, confirmation=preview["confirmation_token"])
    assert backend.broadcast.call_count == 1
    assert Workbench(tmp_path).snapshot("testnet4", draft_id)["selected"]["history"]["status"] == "UNKNOWN"


def test_spent_before_sign_and_before_broadcast(tmp_path):
    work, backend, draft_id = public_work(tmp_path, "p2pkh")
    backend.get_utxos.return_value = []
    with pytest.raises(LabError):
        work.action("sign", "testnet4", draft_id, signer="a")
    preview = work.action("broadcast_preview", "testnet4", draft_id)["result"]
    with pytest.raises(LabError):
        work.action("broadcast", "testnet4", draft_id, confirmation=preview["confirmation_token"])
    backend.broadcast.assert_not_called()
