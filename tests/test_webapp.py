import json
from http.client import HTTPConnection
from threading import Thread

import pytest

from src.models import LabError
from src.webapp import DemoSession, make_server


@pytest.fixture
def demo(tmp_path):
    session = DemoSession(tmp_path)
    session.action("setup")
    return session


def test_visual_p2pkh_flow_and_tamper(demo):
    demo.action("fund", value=120000)
    demo.action("build", amount=70000, rate=3)
    demo.action("sign_a")
    original = demo.cases["p2pkh"]["signed"]["raw_tx_hex"]
    demo.action("verify")
    case = demo.cases["p2pkh"]
    assert case["result"]["verification"]["ok"]
    assert case["result"]["verification"]["trace"]
    assert sum(o["value_sat"] for o in case["draft"]["outputs"]) + case["draft"]["fee_sat"] == 120000
    demo.action("tamper")
    assert not case["result"]["verification"]["ok"]
    assert case["signed"]["raw_tx_hex"] == original
    demo.action("verify")
    assert case["result"]["verification"]["ok"]


def test_visual_multisig_missing_signature_and_reverse_order(demo):
    kind = "multisig"
    demo.action("fund", kind)
    demo.action("build", kind)
    demo.action("sign_b", kind)
    demo.action("missing", kind)
    assert not demo.cases[kind]["result"]["verification"]["ok"]
    with pytest.raises(LabError):
        demo.action("combine", kind)
    demo.action("sign_a", kind)
    demo.action("combine", kind)
    demo.action("verify", kind)
    assert demo.cases[kind]["result"]["verification"]["ok"]
    demo.action("tamper", kind)
    assert not demo.cases[kind]["result"]["verification"]["ok"]


def test_rebuild_clears_signatures_and_reset_preserves_old_files(demo):
    demo.action("fund")
    demo.action("build")
    demo.action("sign_a")
    demo.action("build", amount=50000)
    assert demo.cases["p2pkh"]["signed"] is None
    old_secret = demo.service.store.path("secrets", "alice")
    demo.action("reset")
    assert not demo.wallets
    assert old_secret.exists()
    with pytest.raises(LabError):
        demo.action("fund")


def test_visual_api_guards_and_assets(tmp_path):
    server = make_server(0, tmp_path)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    conn = HTTPConnection("127.0.0.1", server.server_port, timeout=5)

    def call(method, path, body=None, headers=None):
        conn.request(method, path, body, headers or {})
        response = conn.getresponse()
        return response.status, response.read()

    try:
        for path in ("/", "/demo", "/app.js", "/style.css", "/workbench.js", "/workbench.css"):
            status, body = call("GET", path)
            assert status == 200 and body
        status, body = call("GET", "/api/state")
        token = json.loads(body)["token"]
        assert status == 200
        assert call("POST", "/api/action", '{"action":"setup"}')[0] == 403
        headers = {"Content-Type": "application/json", "X-Demo-Token": token}
        assert call("POST", "/api/action", '{"action":"setup"}', headers)[0] == 200
        assert call("POST", "/api/action", '{"action":"fund","kind":"testnet4"}', headers)[0] == 400
        assert call("POST", "/api/action", '{"action":"broadcast"}', headers)[0] == 400
        assert call("GET", "/api/state", headers={"Host":"evil.example"})[0] == 403
        assert call("POST", "/api/action", '{"action":"reset"}', dict(headers, Origin="https://evil.example"))[0] == 403
        assert call("GET", "/../data/secrets/alice.json")[0] == 404
        status, body = call("GET", "/api/work/state?network=testnet4")
        assert status == 200 and json.loads(body)["state"]["wallets"] == []
        assert call("GET", "/api/work/state?network=mainnet")[0] == 400
        assert call("POST", "/api/work/action", '{"action":"create_wallet","alias":"web-a"}')[0] == 403
        status, body = call("POST", "/api/work/action", '{"action":"create_wallet","alias":"web-a"}', headers)
        assert status == 200 and json.loads(body)["state"]["wallets"][0]["alias"] == "web-a"
        assert b'"wif"' not in body
        assert call("POST", "/api/work/action", '{"action":"fund","address":"bad"}', headers)[0] == 400
        _, body = call("GET", "/api/state")
        assert b'"wif"' not in body and b'"private_key"' not in body
    finally:
        conn.close()
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
