"""End-to-end offline; không gọi REST, không broadcast."""
from .config import Config
from .storage import Store
from .wallet import create_wallet, load_key, multisig_info
from .backends.offline import OfflineBackend
from .transaction import build, decode
from .script_engine import verify
from . import p2pkh, multisig
from dataclasses import replace


def run_demo(data_root):
    config = Config("offline", data_root)
    store = Store(config)
    wallets = []
    for alias in ("demo-alice", "demo-bob"):
        path = store.path("public", "wallet-" + alias)
        wallets.append(store.load("public", "wallet-" + alias) if path.exists() else create_wallet(store, alias))
    a, b = wallets
    backend = OfflineBackend(store)
    u = backend.fund(a["address"], nonce=11)
    d1 = build("offline", u[:1], a["address"], b["address"], 60000)
    s1 = p2pkh.sign(d1, load_key(store, "demo-alice"), "offline")
    vault = multisig_info(a["public_key_hex"], b["public_key_hex"], "offline", "demo-vault")
    store.save("public", "multisig-demo-vault", vault)
    u2 = backend.fund(vault["address"], nonce=12)
    d2 = build("offline", u2[:1], vault["address"], b["address"], 60000,
               redeem_script_hex=vault["redeem_script_hex"])
    sig_a = multisig.sign(d2, load_key(store, "demo-alice"), "offline")
    sig_b = multisig.sign(d2, load_key(store, "demo-bob"), "offline")
    s2 = multisig.combine(d2, [sig_b, sig_a], "offline")
    for d, signed in ((d1, s1), (d2, s2)):
        store.save("drafts", d["draft_id"], d)
        store.save("signed", d["draft_id"], signed)
    tampered = decode(s1["raw_tx_hex"])
    tampered.vout[0] = replace(tampered.vout[0], value=tampered.vout[0].value - 1)
    from .models import UTXO
    return dict(mode="OFFLINE_TEST", note="Hai signer local cùng máy; fixture không có trên blockchain công khai.",
                p2pkh=dict(draft_id=d1["draft_id"], txid=s1["txid"], local_verified=s1["verification"]["ok"]),
                multisig=dict(draft_id=d2["draft_id"], txid=s2["txid"], local_verified=s2["verification"]["ok"], signing_order="B rồi A; combine theo pubkey A,B"),
                tampered_output_rejected=not verify(tampered, UTXO(**d1["prevouts"][0]))["ok"],
                public_status="PENDING_USER_ACTION")
