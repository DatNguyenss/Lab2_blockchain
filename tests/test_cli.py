import json
import pytest
from src.cli import main
from src.demo import run_demo


def test_help(capsys):
    with pytest.raises(SystemExit) as exc: main(["--help"])
    assert exc.value.code == 0
    assert "multisig" in capsys.readouterr().out


def test_wallet_cli(tmp_path,capsys):
    args = ["--data-dir",str(tmp_path)]
    assert main(args+["wallet","create","alice"]) == 0
    assert main(args+["wallet","show","alice"]) == 0
    assert main(args+["wallet","list"]) == 0
    assert main(args+["wallet","create","alice"]) == 1
    assert "wif" not in capsys.readouterr().out.lower()


def test_demo_and_evidence_cli(tmp_path,capsys):
    args = ["--data-dir",str(tmp_path)]
    assert main(args+["demo"]) == 0
    result = run_demo(tmp_path)
    assert result["p2pkh"]["local_verified"] and result["multisig"]["local_verified"]
    assert result["tampered_output_rejected"]
    draft_id = result["multisig"]["draft_id"]
    assert main(args+["tx","verify",draft_id,"--trace"]) == 0
    assert main(args+["tx","broadcast",draft_id]) == 1
    out = tmp_path / "evidence.json"
    assert main(args+["evidence","export",draft_id,"--out",str(out)]) == 0
    assert "raw_tx_hex" not in json.loads(out.read_text(encoding="utf-8"))
    # Re-running demo keeps the same wallet keys.
    from src.config import Config
    from src.storage import Store
    s = Store(Config("offline", tmp_path))
    before = s.load("public","wallet-demo-alice")["address"]
    run_demo(tmp_path)
    assert s.load("public","wallet-demo-alice")["address"] == before


def test_menu_invalid_then_exit(monkeypatch,tmp_path,capsys):
    values = iter(["bad","0"])
    monkeypatch.setattr("builtins.input",lambda:next(values))
    assert main(["--data-dir",str(tmp_path),"menu"]) == 0
    assert "không hợp lệ" in capsys.readouterr().out


def test_mainnet_rejected():
    with pytest.raises(SystemExit) as exc: main(["--network","mainnet","demo"])
    assert exc.value.code != 0


def test_separate_signers_cli(tmp_path,capsys):
    from src.config import Config
    from src.storage import Store
    args = ["--data-dir",str(tmp_path)]
    for alias in ("a","b"):
        assert main(args+["wallet","create",alias]) == 0
    store = Store(Config("offline",tmp_path))
    a,b = [store.load("public","wallet-"+x) for x in ("a","b")]
    assert main(args+["multisig","create","vault","--pub-a",a["public_key_hex"],"--pub-b",b["public_key_hex"]]) == 0
    vault = store.load("public","multisig-vault")
    assert main(args+["fixture","fund",vault["address"]]) == 0
    assert main(args+["multisig","build","vault","--to",b["address"],"--amount","60000"]) == 0
    draft = store.list("drafts")[0]
    export_path = tmp_path/"unsigned.json"
    assert main(args+["draft","export",draft,"--out",str(export_path)]) == 0
    assert main(args+["draft","import",str(export_path)]) == 0
    partials = [tmp_path/"pa.json", tmp_path/"pb.json"]
    for alias,path in zip(("a","b"),partials):
        assert main(args+["multisig","sign",draft,"--signer",alias,"--out",str(path)]) == 0
    assert main(args+["multisig","combine",draft,str(partials[1]),str(partials[0])]) == 0
    assert main(args+["tx","verify",draft,"--trace"]) == 0


def test_p2pkh_cli_full(tmp_path,capsys):
    from src.storage import Store
    from src.config import Config
    args = ["--data-dir", str(tmp_path)]
    assert main(args+["wallet","create","alice"]) == 0
    assert main(args+["wallet","create","bob"]) == 0
    store = Store(Config("offline",tmp_path))
    alice = store.load("public","wallet-alice")
    bob = store.load("public","wallet-bob")
    assert main(args+["fixture","fund",alice["address"]]) == 0
    assert main(args+["utxo","list",alice["address"]]) == 0
    assert main(args+["p2pkh","build","alice","--to",bob["address"],"--amount","60000"]) == 0
    draft = store.list("drafts")[0]
    assert main(args+["tx","preview",draft]) == 0
    assert main(args+["p2pkh","sign",draft,"--signer","alice"]) == 0
    assert main(args+["tx","verify",draft,"--trace"]) == 0
    assert main(args+["fees"]) == 0
