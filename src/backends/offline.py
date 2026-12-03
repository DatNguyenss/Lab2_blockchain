from btclib.tx import Tx, TxIn, TxOut, OutPoint
from ..models import LabError, UnsupportedOperation, UTXO, integer
from ..wallet import address_script


def fixture_transaction(address, value=100_000, nonce=1):
    integer(value, "value", 1)
    integer(nonce, "nonce", 1, 255)
    # Consistent synthetic prevout; deliberately not a real chain transaction.
    return Tx(1, 0, [TxIn(OutPoint(bytes([nonce]) * 32, 0), b"", 0xffffffff)],
              [TxOut(value, address_script(address))])


class OfflineBackend:
    network = "offline"

    def __init__(self, store):
        if store.config.network != "offline":
            raise LabError("Fixture chỉ được tạo trong OFFLINE_TEST.")
        self.store = store

    def fund(self, address, value=100_000, nonce=1):
        tx = fixture_transaction(address, value, nonce)
        self.store.save("fixtures", tx.id.hex(), dict(schema_version=1, network="offline",
                        raw_tx_hex=tx.serialize(False).hex(), label="OFFLINE_TEST synthetic"))
        return self.get_utxos(address)

    def get_transaction_hex(self, txid):
        return self.store.load("fixtures", txid)["raw_tx_hex"]

    def get_transaction(self, txid):
        from ..transaction import transaction_summary
        return transaction_summary(self.get_transaction_hex(txid), self.network)

    def get_utxos(self, address):
        script = address_script(address).hex()
        result = []
        for txid in self.store.list("fixtures"):
            tx = Tx.parse(self.get_transaction_hex(txid))
            for i, out in enumerate(tx.vout):
                if out.script_pub_key.script.hex() == script:
                    result.append(UTXO("offline", txid, i, out.value, script))
        return result

    def get_status(self, txid):
        self.get_transaction_hex(txid)
        return dict(status="OFFLINE_TEST", confirmed=False)

    def get_fee_rate(self):
        return 2

    def broadcast(self, raw_tx_hex):
        raise UnsupportedOperation("OFFLINE_TEST cấm broadcast; fixture không tồn tại trên chain.")
