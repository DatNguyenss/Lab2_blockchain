import pytest
from btclib import b58
from src.models import LabError
from src.wallet import create_wallet, load_key, address_script, multisig_info, valid_pubkey
from src.config import Config


def test_persistent_wallet(lab):
    store = lab["store"]
    a = create_wallet(store, "alice")
    key = load_key(store, "alice")
    from btclib.key import PrvKeyData
    assert PrvKeyData(key, "testnet").pub.sec.hex() == a["public_key_hex"]
    assert len(bytes.fromhex(a["script_pubkey_hex"])) == 25
    assert a["script_pubkey_hex"] == "76a914" + a["pubkey_hash_hex"] + "88ac"
    assert a["address"] == store.load("public", "wallet-alice")["address"]
    with pytest.raises(LabError):
        create_wallet(store, "alice")
    assert load_key(store, "alice") == key


@pytest.mark.parametrize("network", ["mainnet", "signet", "", "TESTNET4"])
def test_bad_network(network):
    with pytest.raises(LabError):
        Config(network)


@pytest.mark.parametrize("address", ["1BoatSLRHtKNngkdXEeobR76b53LETtpyT", "invalid", "mrCDrCybB6J1vRfbwM5hemdJz73FwDBC8x"])
def test_bad_address(address):
    with pytest.raises(LabError):
        address_script(address)


def test_mainnet_wif_rejected(lab):
    store = lab["store"]
    create_wallet(store, "a")
    store.save("secrets", "a", dict(schema_version=1, network="offline", wif=b58.wif_from_prv_key(1, "mainnet")))
    with pytest.raises(LabError):
        load_key(store, "a")


def test_multisig_structure(lab):
    m = lab["m"]
    assert len(bytes.fromhex(m["redeem_script_hex"])) == 71
    assert m["script_pubkey_hex"] == "a914" + m["script_hash_hex"] + "87"
    assert len(address_script(m["address"])) == 23
    with pytest.raises(LabError):
        multisig_info(lab["a"]["public_key_hex"], lab["a"]["public_key_hex"], "offline")


@pytest.mark.parametrize("key", ["00", "02" + "ff"*32, "04" + "01"*64, "xyz"])
def test_bad_pubkey(key):
    with pytest.raises(LabError):
        valid_pubkey(key)
