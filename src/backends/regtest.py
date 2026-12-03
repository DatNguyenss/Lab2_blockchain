"""RPC localhost, cookie auth; không khởi động/cài/xóa node."""
from decimal import Decimal
import json
import os
from pathlib import Path
from urllib.parse import urlparse
import requests
from ..models import LabError, BroadcastUnknown, UTXO, hex_bytes
from ..transaction import prevout_from_raw
from ..wallet import address_script


def btc_to_sat(value):
    if isinstance(value, (float, bool)):
        raise LabError("RPC tiền phải parse Decimal chính xác, không float/bool.")
    amount = Decimal(str(value)) * 100_000_000
    if amount != amount.to_integral_value() or amount <= 0:
        raise LabError("RPC amount không chuyển chính xác sang satoshi.")
    return int(amount)


class RegtestBackend:
    network = "regtest"

    def __init__(self, config):
        self.url = os.environ.get("LAB_RPC_URL", "http://127.0.0.1:18443")
        url = urlparse(self.url)
        if url.scheme != "http" or url.hostname not in ("127.0.0.1", "localhost", "::1") or url.username or url.password or url.query or url.fragment:
            raise LabError("Regtest RPC phải localhost, không credentials trong URL.")
        try:
            self.auth = tuple(Path(os.environ["LAB_RPC_COOKIE"]).read_text().strip().split(":", 1))
            if len(self.auth) != 2:
                raise ValueError()
        except (KeyError, OSError, ValueError) as exc:
            raise LabError("Đặt LAB_RPC_COOKIE tới cookie node regtest cục bộ.") from exc
        if self.rpc("getblockchaininfo")["chain"] != "regtest":
            raise LabError("RPC chain không phải regtest; dừng.")

    def rpc(self, method, *params):
        try:
            response = requests.post(self.url, auth=self.auth, json={"jsonrpc":"2.0", "id":"lab", "method":method, "params":list(params)},
                                     timeout=(5, 20), allow_redirects=False)
            body = json.loads(response.text, parse_float=Decimal)
        except (requests.RequestException, ValueError) as exc:
            if method == "sendrawtransaction":
                raise BroadcastUnknown("UNKNOWN: RPC send không rõ kết quả; tra local TXID.") from exc
            raise LabError("RPC không khả dụng/JSON lỗi.") from exc
        if body.get("error"):
            raise LabError(f"RPC từ chối {method}, code={body['error'].get('code')}; kiểm tra node.")
        return body["result"]

    def get_utxos(self, address):
        script = address_script(address).hex()
        result = self.rpc("scantxoutset", "start", ["addr(" + address + ")"])
        out = []
        for item in result["unspents"]:
            u = UTXO("regtest", item["txid"], item["vout"], btc_to_sat(item["amount"]), item["scriptPubKey"], True, item["height"])
            if u.script_pubkey_hex != script:
                raise LabError("RPC scan script khác address.")
            # blockhash allows lookup without txindex.
            blockhash = self.rpc("getblockhash", item["height"])
            raw = self.rpc("getrawtransaction", u.txid, False, blockhash)
            actual = prevout_from_raw("regtest", u.txid, u.vout, raw, True, u.block_height)
            if actual != u:
                raise LabError("RPC prevout khác metadata.")
            out.append(u)
        return out

    def get_transaction_hex(self, txid):
        hex_bytes(txid, "txid", 32)
        # First try mempool/txindex. Otherwise locate confirmed tx in local blocks.
        try:
            return self.rpc("getrawtransaction", txid)
        except LabError:
            for height in range(self.rpc("getblockcount"), -1, -1):
                blockhash = self.rpc("getblockhash", height)
                if txid in self.rpc("getblock", blockhash)["tx"]:
                    return self.rpc("getrawtransaction", txid, False, blockhash)
            raise LabError("Không tìm thấy transaction trên node regtest.")

    def get_transaction(self, txid):
        from ..transaction import transaction_summary
        return transaction_summary(self.get_transaction_hex(txid), self.network)

    def get_status(self, txid):
        hex_bytes(txid, "txid", 32)
        try:
            self.rpc("getmempoolentry", txid)
            return dict(status="MEMPOOL_OBSERVED", confirmed=False)
        except LabError:
            for height in range(self.rpc("getblockcount"), -1, -1):
                blockhash = self.rpc("getblockhash", height)
                block = self.rpc("getblock", blockhash)
                if txid in block["tx"]:
                    return dict(status="CONFIRMED_REGTEST", confirmed=True, block_height=height,
                                block_hash=blockhash, confirmations=block["confirmations"])
            raise LabError("Không tìm thấy TXID trên chain/mempool regtest; giữ trạng thái chưa biết.")

    def get_fee_rate(self):
        return 2

    def broadcast(self, raw_tx_hex):
        from btclib.tx import Tx
        preflight = self.rpc("testmempoolaccept", [raw_tx_hex])[0]
        if not preflight["allowed"]:
            raise LabError("Core testmempoolaccept từ chối; xem node policy.")
        txid = self.rpc("sendrawtransaction", raw_tx_hex)
        if txid != Tx.parse(raw_tx_hex).id.hex():
            raise BroadcastUnknown("UNKNOWN: Core TXID không khớp local.")
        return txid
