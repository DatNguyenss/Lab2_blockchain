import time
import requests
from btclib.tx import Tx
from ..config import API_URLS, MAX_RATE
from ..models import LabError, BroadcastUnknown, UTXO, hex_bytes, integer
from ..transaction import prevout_from_raw
from ..wallet import address_script


class MempoolBackend:
    def __init__(self, config, session=None):
        if config.network not in API_URLS:
            raise LabError("REST chỉ hỗ trợ Testnet4/Testnet3 explicit.")
        self.network = config.network
        self.base_url = API_URLS[config.network]  # No user-provided URL, no mainnet.
        self.session = session or requests.Session()

    def request(self, method, path, *, data=None):
        attempts = 3 if method == "GET" else 1
        for attempt in range(attempts):
            try:
                response = self.session.request(method, self.base_url + path, data=data,
                            headers={"Content-Type": "text/plain"} if method == "POST" else {},
                            timeout=(5, 20), allow_redirects=False)
            except requests.RequestException as exc:
                if method == "POST":
                    raise BroadcastUnknown("UNKNOWN: POST không rõ kết quả; tra TXID local trước khi gửi lại.") from exc
                if attempt + 1 < attempts:
                    time.sleep(0.2 * 2**attempt)
                    continue
                raise LabError("GET timeout/lỗi kết nối sau 3 lần; thử lại sau.") from exc
            if response.status_code == 200:
                if len(response.content) > 4_000_000:
                    raise LabError("Response quá lớn.")
                return response
            retryable = response.status_code == 429 or response.status_code >= 500
            if method == "POST" and retryable:
                raise BroadcastUnknown("UNKNOWN: server lỗi sau POST; tra TXID trước khi thử lại.")
            if retryable and attempt + 1 < attempts:
                time.sleep(0.2 * 2**attempt)
                continue
            raise LabError(f"API HTTP {response.status_code}; không redirect, không ghi response bí mật.")

    def json(self, path):
        try:
            return self.request("GET", path).json()
        except ValueError as exc:
            raise LabError("API trả JSON không hợp lệ.") from exc

    def get_transaction(self, txid):
        hex_bytes(txid, "txid", 32)
        result = self.json("/tx/" + txid)
        if not isinstance(result, dict) or result.get("txid") != txid or not isinstance(result.get("vout"), list):
            raise LabError("Transaction API sai schema/TXID.")
        from ..transaction import transaction_summary
        actual = transaction_summary(self.get_transaction_hex(txid), self.network)
        if len(actual["outputs"]) != len(result["vout"]):
            raise LabError("API output count khác raw transaction.")
        for out, meta in zip(actual["outputs"], result["vout"]):
            if not isinstance(meta, dict) or type(meta.get("value")) is not int or out["value_sat"] != meta["value"] or out["script_pubkey_hex"] != meta.get("scriptpubkey"):
                raise LabError("API output value/script khác raw transaction.")
        return actual

    def get_transaction_hex(self, txid):
        hex_bytes(txid, "txid", 32)
        raw = self.request("GET", "/tx/" + txid + "/hex").text.strip()
        from ..transaction import decode
        if decode(raw).id.hex() != txid:
            raise LabError("Raw API không khớp TXID.")
        return raw

    def get_status(self, txid):
        hex_bytes(txid, "txid", 32)
        status = self.json("/tx/" + txid + "/status")
        if not isinstance(status, dict) or type(status.get("confirmed")) is not bool:
            raise LabError("Status API sai schema.")
        if status["confirmed"]:
            integer(status.get("block_height"), "block_height", 0)
            hex_bytes(status.get("block_hash"), "block_hash", 32)
        return dict(status="CONFIRMED_TESTNET" if status["confirmed"] else "MEMPOOL_OBSERVED", **status)

    def get_utxos(self, address):
        script = address_script(address).hex()
        records = self.json("/address/" + address + "/utxo")
        if not isinstance(records, list):
            raise LabError("UTXO API phải là list.")
        result, seen = [], set()
        try:
            for record in records:
                status = record["status"]
                u = UTXO(self.network, record["txid"], record["vout"], record["value"], script,
                         status["confirmed"], status.get("block_height"))
                if (u.txid, u.vout) in seen:
                    raise LabError("API trả duplicate outpoint.")
                seen.add((u.txid, u.vout))
                actual = prevout_from_raw(self.network, u.txid, u.vout, self.get_transaction_hex(u.txid),
                                         u.confirmed, u.block_height)
                if actual != u:
                    raise LabError("UTXO value/script không khớp raw prevout.")
                if u.confirmed:
                    result.append(u)
            return result
        except (KeyError, TypeError, IndexError) as exc:
            raise LabError("UTXO API sai schema.") from exc

    def get_fee_rate(self):
        result = self.json("/v1/fees/recommended")
        if not isinstance(result, dict):
            raise LabError("Fee API sai schema.")
        return integer(result.get("hourFee"), "hourFee", 1, MAX_RATE)

    def broadcast(self, raw_tx_hex):
        local = Tx.parse(raw_tx_hex).id.hex()
        returned = self.request("POST", "/tx", data=raw_tx_hex).text.strip()
        if returned != local:
            raise BroadcastUnknown("UNKNOWN: response TXID khác TXID local; không tự gửi lại.")
        return returned
