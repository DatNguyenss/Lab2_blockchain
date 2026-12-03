from dataclasses import dataclass
from pathlib import Path

from .models import LabError

NETWORKS = ("offline", "testnet4", "testnet3", "regtest")
API_URLS = {
    "testnet4": "https://mempool.space/testnet4/api",
    "testnet3": "https://mempool.space/testnet/api",
}
MAX_MONEY = 21_000_000 * 100_000_000
MAX_FEE = 100_000
MAX_RATE = 100


@dataclass(frozen=True)
class Config:
    network: str = "offline"
    data_root: Path = Path("data")

    def __post_init__(self):
        if self.network not in NETWORKS:
            raise LabError("Mạng không được hỗ trợ; mainnet bị cấm.")

    @property
    def directory(self):
        return self.data_root / self.network

    @property
    def label(self):
        return "OFFLINE_TEST" if self.network == "offline" else self.network.upper()

    def explorer(self, txid):
        return API_URLS[self.network].removesuffix("/api") + "/tx/" + txid if self.network in API_URLS else None
