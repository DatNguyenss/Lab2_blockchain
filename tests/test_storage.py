import json
import pytest
from src.storage import read_json, write_json, alias_name, Store
from src.models import LabError
from src.config import Config
from src.evidence import export_evidence
from src.wallet import create_wallet
from src import p2pkh, multisig


@pytest.mark.parametrize("alias", ["../x", "..", "a/b", "a\\b", "", "a"*65, "C:secret"])
def test_path_traversal(alias):
    with pytest.raises(LabError): alias_name(alias)


def test_atomic_and_corrupt(tmp_path):
    p = tmp_path / "value.json"
    write_json(p, {"a": 1})
    with pytest.raises(LabError): write_json(p, {"a": 2}, exclusive=True)
    assert read_json(p) == {"a":1}
    p.write_text("{bad", encoding="utf-8")
    with pytest.raises(LabError): read_json(p)
    assert p.read_text() == "{bad"
    assert not list(tmp_path.glob(".tmp-*"))


def test_network_store_isolation(lab):
    store = lab["store"]
    wallet = create_wallet(store, "a")
    assert not Store(Config("testnet4", store.config.data_root)).path("public", "wallet-a").exists()
    wallet["network"] = "testnet4"
    store.save("public", "foreign", wallet)
    with pytest.raises(LabError): store.load("public", "foreign")


def test_no_secrets_or_signatures_in_unbroadcast_evidence(lab):
    signed = p2pkh.sign(lab["d"], 1, "offline")
    exported = export_evidence(lab["config"],lab["d"],signed)
    raw = json.dumps(exported).lower()
    for field in ["wif", "private_key", "raw_tx_hex", "signature_hex", "rpc_cookie"]:
        assert field not in raw
    assert signed["raw_tx_hex"] not in raw
    assert "raw_tx_hex" not in lab["d"]
    partial = multisig.sign(lab["dm"], 1, "offline")
    assert "wif" not in json.dumps(partial)


def test_export_raw_only_after_explicit_broadcast(lab):
    signed = p2pkh.sign(lab["d"],1,"offline")
    record = dict(txid=signed["txid"], status="UNKNOWN", user_broadcast=True)
    assert "raw_tx_hex" not in export_evidence(lab["config"],lab["d"],signed,record)
    record["status"] = "BROADCAST_ACCEPTED"
    assert export_evidence(lab["config"],lab["d"],signed,record)["raw_tx_hex"] == signed["raw_tx_hex"]


def test_nested_export_allowlist(lab):
    import copy
    d = copy.deepcopy(lab["d"])
    d["outputs"][0]["wif"] = "DO_NOT_EXPORT"
    d["prevouts"][0]["private_key"] = "DO_NOT_EXPORT"
    signed = p2pkh.sign(lab["d"],1,"offline")
    signed["verification"]["signature_hex"] = "DO_NOT_EXPORT"
    signed["verification"]["trace"] = ["DO_NOT_EXPORT"]
    result = json.dumps(export_evidence(lab["config"],d,signed))
    assert "DO_NOT_EXPORT" not in result
