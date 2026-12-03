from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import re


class LabError(ValueError):
    """Lỗi nghiệp vụ an toàn để trình bày, không chứa secret."""


class UnsupportedOperation(LabError):
    pass


class BroadcastUnknown(LabError):
    pass


def now():
    return datetime.now(timezone.utc).isoformat()


def integer(value, name, minimum=0, maximum=21_000_000 * 100_000_000):
    if type(value) is not int or not minimum <= value <= maximum:
        raise LabError(f"{name}: cần số nguyên trong [{minimum}, {maximum}].")
    return value


def hex_bytes(value, name="hex", size=None):
    if not isinstance(value, str) or len(value) % 2 or not re.fullmatch(r"[0-9a-f]*", value):
        raise LabError(f"{name}: hex thường không hợp lệ.")
    raw = bytes.fromhex(value)
    if size is not None and len(raw) != size:
        raise LabError(f"{name}: sai độ dài.")
    return raw


@dataclass(frozen=True)
class UTXO:
    network: str
    txid: str
    vout: int
    value_sat: int
    script_pubkey_hex: str
    confirmed: bool = True
    block_height: int | None = None

    def __post_init__(self):
        hex_bytes(self.txid, "txid", 32)
        integer(self.vout, "vout", 0, 0xFFFFFFFF)
        integer(self.value_sat, "value_sat", 1)
        if not hex_bytes(self.script_pubkey_hex, "scriptPubKey"):
            raise LabError("scriptPubKey rỗng.")
        if type(self.confirmed) is not bool:
            raise LabError("confirmed phải là boolean.")
        if self.network not in ("offline", "testnet4", "testnet3", "regtest"):
            raise LabError("Sai network UTXO.")
        if self.block_height is not None:
            integer(self.block_height, "block_height")

    def to_dict(self):
        return asdict(self)


@dataclass
class VerificationResult:
    ok: bool
    stage: str
    error_code: str | None
    human_message: str
    verifier_name: str = "btclib.script.engine.verify_input"

    def to_dict(self):
        return asdict(self)
