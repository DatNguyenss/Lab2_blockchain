from pathlib import Path
import pytest
import requests
from btclib.key import PrvKeyData
from src.config import Config
from src.storage import Store
from src.wallet import public_info, multisig_info
from src.backends.offline import OfflineBackend
from src.transaction import build


@pytest.fixture(autouse=True)
def no_internet(monkeypatch, request):
    if request.node.get_closest_marker("regtest"):
        return
    def blocked(*args, **kwargs):
        raise AssertionError("Unit tests cấm gọi internet; mock HTTP transport.")
    monkeypatch.setattr(requests.sessions.Session, "request", blocked)


@pytest.fixture
def lab(tmp_path):
    store = Store(Config("offline", tmp_path))
    a = public_info(PrvKeyData(1, "testnet").pub.sec.hex(), "offline", "a")
    b = public_info(PrvKeyData(2, "testnet").pub.sec.hex(), "offline", "b")
    c = public_info(PrvKeyData(3, "testnet").pub.sec.hex(), "offline", "c")
    m = multisig_info(a["public_key_hex"], b["public_key_hex"], "offline")
    backend = OfflineBackend(store)
    u = backend.fund(a["address"])[0]
    um = backend.fund(m["address"], nonce=2)[0]
    d = build("offline", [u], a["address"], b["address"], 60000)
    dm = build("offline", [um], m["address"], b["address"], 60000, redeem_script_hex=m["redeem_script_hex"])
    return dict(store=store, config=store.config, backend=backend, a=a, b=b, c=c, m=m, u=u, um=um, d=d, dm=dm)
