from decimal import Decimal
import pytest
from src.models import LabError
from src.backends.regtest import btc_to_sat, RegtestBackend
from src.config import Config


def test_decimal_money():
    assert btc_to_sat(Decimal("0.00123456")) == 123456
    with pytest.raises(LabError): btc_to_sat(Decimal("0.000000001"))


@pytest.mark.parametrize("url", ["https://remote.example:18443", "http://example.com", "http://user:pass@localhost:18443", "http://localhost:18443/?secret=x"])
def test_rpc_remote_rejected(monkeypatch,url):
    monkeypatch.setenv("LAB_RPC_URL",url)
    with pytest.raises(LabError): RegtestBackend(Config("regtest"))
