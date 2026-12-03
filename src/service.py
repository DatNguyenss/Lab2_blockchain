from .models import LabError, BroadcastUnknown, now
from .storage import Store
from .backends import make_backend
from .transaction import validate_draft, validate_signed, check_prevout
from .script_engine import verify


class LabService:
    def __init__(self, config, backend=None):
        self.config = config
        self.store = Store(config)
        self._backend = backend

    @property
    def backend(self):
        if self._backend is None:
            self._backend = make_backend(self.config, self.store)
        return self._backend

    def validate_funding(self, draft):
        _, u = validate_draft(draft, self.config.network)
        check_prevout(self.backend, u)
        available = self.backend.get_utxos(draft["sender_address"])
        if u not in available:
            raise LabError("Outpoint đã spent/không confirmed hoặc metadata thay đổi; tạo draft mới.")

    def verify_signed(self, draft, signed, trace=False):
        tx = validate_signed(draft, signed, self.config.network)
        _, u = validate_draft(draft, self.config.network)
        return verify(tx, u, trace)

    def confirmation_token(self, signed):
        return f"{self.config.network.upper()} {signed['txid'][:12]}"

    def broadcast(self, draft, signed, confirmation):
        if self.config.network == "offline":
            raise LabError("OFFLINE_TEST cấm broadcast.")
        result = self.verify_signed(draft, signed)
        if not result["ok"]:
            raise LabError("Không thể broadcast: Script chưa hợp lệ.")
        if confirmation != self.confirmation_token(signed):
            raise LabError("Đã hủy: xác nhận không khớp; không gửi POST.")
        previous = self.store.path("history", signed["txid"])
        if previous.exists():
            record = self.store.load("history", signed["txid"])
            if record["status"] != "REJECTED":
                raise LabError("Đã có lần broadcast/UNKNOWN; dùng tx status để tra cứu, không tự gửi lại.")
        self.validate_funding(draft)
        record = dict(schema_version=1, network=self.config.network, txid=signed["txid"],
                      draft_id=draft["draft_id"], status="UNKNOWN", timestamp=now(), user_broadcast=True,
                      funding_outpoints=draft["prevouts"], fee_sat=draft["fee_sat"], purpose=draft["script_type"])
        # Persist UNKNOWN before network side effect, surviving interruption.
        self.store.save("history", signed["txid"], record)
        try:
            returned = self.backend.broadcast(signed["raw_tx_hex"])
            if returned != signed["txid"]:
                raise BroadcastUnknown("UNKNOWN: TXID backend khác local.")
            record["status"] = "BROADCAST_ACCEPTED"
        except BroadcastUnknown:
            raise
        except LabError:
            record["status"] = "REJECTED"
            self.store.save("history", signed["txid"], record)
            raise
        self.store.save("history", signed["txid"], record)
        return record

    def refresh(self, txid):
        record = self.store.load("history", txid)
        # Failed lookup leaves persisted UNKNOWN/previous status intact.
        state = self.backend.get_status(txid)
        record.update(state, timestamp=now())
        self.store.save("history", txid, record)
        return record
