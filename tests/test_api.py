from dataclasses import replace
import json
from unittest.mock import Mock
import pytest
import requests
from src.config import Config
from src.models import LabError, BroadcastUnknown
from src.backends.mempool import MempoolBackend
from src.service import LabService
from src.storage import Store
from src import p2pkh
from src.transaction import build


def response(value=None, text=None, status=200):
    r = Mock()
    r.status_code = status
    r.content = b"mock"
    r.text = text if text is not None else json.dumps(value)
    r.json.return_value = value
    return r


@pytest.fixture
def api(monkeypatch):
    monkeypatch.setattr("src.backends.mempool.time.sleep", lambda _: None)
    session = Mock()
    return MempoolBackend(Config("testnet4"), session), session


def test_valid_utxo_and_allowlist(lab, api):
    backend, session = api
    u = lab["u"]
    session.request.side_effect = [response([dict(txid=u.txid,vout=0,value=u.value_sat,status=dict(confirmed=True))]),
                                   response(text=lab["backend"].get_transaction_hex(u.txid))]
    result = backend.get_utxos(lab["a"]["address"])
    assert result == [replace(u, network="testnet4")]
    for call in session.request.call_args_list:
        assert call.args[1].startswith("https://mempool.space/testnet4/api/")
        assert call.kwargs["timeout"] == (5,20)
        assert call.kwargs["allow_redirects"] is False
        assert "verify" not in call.kwargs  # Requests default TLS verification stays on.


def test_empty_utxo(api, lab):
    backend, session = api
    session.request.return_value = response([])
    assert backend.get_utxos(lab["a"]["address"]) == []


@pytest.mark.parametrize("failure", [requests.Timeout(), response(status=429), response(status=503)])
def test_get_bounded_retries(api, failure, lab):
    backend, session = api
    if isinstance(failure, Exception): session.request.side_effect = failure
    else: session.request.return_value = failure
    with pytest.raises(LabError): backend.get_utxos(lab["a"]["address"])
    assert session.request.call_count == 3


@pytest.mark.parametrize("status", [301, 302, 404, 400])
def test_no_retry_or_redirect_for_permanent_error(api, status):
    backend, session = api
    session.request.return_value = response(status=status)
    with pytest.raises(LabError): backend.get_status("00"*32)
    assert session.request.call_count == 1


@pytest.mark.parametrize("payload", [{}, [dict(txid="bad",vout=0,value=1,status=dict(confirmed=True))], [dict(txid="00"*32,vout=True,value=True,status=dict(confirmed=True))]])
def test_bad_schema(api, lab, payload):
    backend, session = api
    session.request.return_value = response(payload)
    with pytest.raises(LabError): backend.get_utxos(lab["a"]["address"])


def test_wrong_prevout_value(api, lab):
    backend, session = api
    u = lab["u"]
    session.request.side_effect = [response([dict(txid=u.txid,vout=0,value=99999,status=dict(confirmed=True))]),
                                   response(text=lab["backend"].get_transaction_hex(u.txid))]
    with pytest.raises(LabError): backend.get_utxos(lab["a"]["address"])


def test_bad_json(api):
    backend, session = api
    r = response()
    r.json.side_effect = ValueError()
    session.request.return_value = r
    with pytest.raises(LabError): backend.get_fee_rate()


@pytest.mark.parametrize("error", [requests.Timeout(), requests.ConnectionError()])
def test_post_unknown_no_retry(api, lab, error):
    backend, session = api
    session.request.side_effect = error
    signed = p2pkh.sign(lab["d"], 1, "offline")
    with pytest.raises(BroadcastUnknown): backend.broadcast(signed["raw_tx_hex"])
    assert session.request.call_count == 1


def test_txid_mismatch(api, lab):
    backend, session = api
    session.request.return_value = response(text="00"*32)
    signed = p2pkh.sign(lab["d"], 1, "offline")
    with pytest.raises(BroadcastUnknown): backend.broadcast(signed["raw_tx_hex"])
    assert session.request.call_count == 1


def public_service(lab, tmp_path):
    u = replace(lab["u"], network="testnet4")
    draft = build("testnet4", [u], lab["a"]["address"], lab["b"]["address"], 60000)
    signed = p2pkh.sign(draft, 1, "testnet4")
    backend = Mock(network="testnet4")
    backend.get_transaction_hex.return_value = lab["backend"].get_transaction_hex(u.txid)
    backend.get_utxos.return_value = [u]
    backend.broadcast.return_value = signed["txid"]
    service = LabService(Config("testnet4", tmp_path), backend)
    return service, backend, draft, signed


def test_cancel_does_not_post(lab, tmp_path):
    service, backend, draft, signed = public_service(lab, tmp_path)
    with pytest.raises(LabError): service.broadcast(draft, signed, "")
    backend.broadcast.assert_not_called()


def test_offline_never_broadcast(lab):
    backend = Mock()
    service = LabService(lab["config"], backend)
    with pytest.raises(LabError): service.broadcast(lab["d"], p2pkh.sign(lab["d"],1,"offline"), "anything")
    backend.broadcast.assert_not_called()


def test_spent_recheck(lab, tmp_path):
    service, backend, draft, signed = public_service(lab, tmp_path)
    backend.get_utxos.return_value = []
    with pytest.raises(LabError): service.broadcast(draft, signed, service.confirmation_token(signed))
    backend.broadcast.assert_not_called()


def test_accepted_and_unknown_history(lab, tmp_path):
    service, backend, draft, signed = public_service(lab, tmp_path)
    backend.broadcast.side_effect = BroadcastUnknown("UNKNOWN")
    token = service.confirmation_token(signed)
    with pytest.raises(BroadcastUnknown): service.broadcast(draft, signed, token)
    assert service.store.load("history", signed["txid"])["status"] == "UNKNOWN"
    with pytest.raises(LabError): service.broadcast(draft, signed, token)
    assert backend.broadcast.call_count == 1
    backend.get_status.return_value = dict(status="CONFIRMED_TESTNET",confirmed=True,block_height=123)
    assert service.refresh(signed["txid"])["status"] == "CONFIRMED_TESTNET"


def test_success_only_accepted(lab, tmp_path):
    service, backend, draft, signed = public_service(lab, tmp_path)
    record = service.broadcast(draft, signed, service.confirmation_token(signed))
    assert record["status"] == "BROADCAST_ACCEPTED"
    assert record["status"] != "CONFIRMED_TESTNET"


def test_tampered_signed_cannot_broadcast(lab, tmp_path):
    service, backend, draft, signed = public_service(lab, tmp_path)
    from src.transaction import decode
    tx = decode(signed["raw_tx_hex"])
    tx.vout[0] = replace(tx.vout[0], value=59000)
    signed["raw_tx_hex"] = tx.serialize(False).hex()
    signed["txid"] = tx.id.hex()
    with pytest.raises(LabError): service.broadcast(draft, signed, service.confirmation_token(signed))
    backend.broadcast.assert_not_called()
