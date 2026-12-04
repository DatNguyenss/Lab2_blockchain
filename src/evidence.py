"""Allowlist export, không raw/partial trước khi broadcast."""
from datetime import datetime, timezone
from .models import now


def only(value, fields):
    return {key: value[key] for key in fields if key in value}


def export_evidence(config, draft, signed=None, record=None):
    result = dict(schema_version=1, mode=config.label, network=config.network, timestamp=now(),
                  draft_id=draft["draft_id"], script_type=draft["script_type"],
                  prevouts=[only(u, ("network", "txid", "vout", "value_sat", "script_pubkey_hex", "confirmed", "block_height")) for u in draft["prevouts"]],
                  outputs=[only(o, ("address", "value_sat", "script_pubkey_hex", "is_change")) for o in draft["outputs"]], fee_sat=draft["fee_sat"],
                  redeem_script_hex=draft["redeem_script_hex"],
                  status=record.get("status", "LOCAL_ONLY") if record else "LOCAL_ONLY")
    if signed:
        result.update(txid=signed["txid"], vsize=signed["vsize"],
                      verification=only(signed["verification"], ("ok", "stage", "error_code", "human_message", "verifier_name", "checks")))
    if record:
        result["broadcast"] = only(record, ("txid", "status", "timestamp", "user_broadcast", "confirmed",
                                            "block_height", "block_hash", "block_time"))
        result["confirmation"] = only(record, ("confirmed", "block_height", "block_hash"))
        if "block_time" in record:
            result["confirmation"]["block_time_unix"] = record["block_time"]
            result["confirmation"]["block_time_utc"] = datetime.fromtimestamp(
                record["block_time"], timezone.utc
            ).isoformat()
        result["explorer_url"] = config.explorer(record["txid"])
        if record.get("user_broadcast") is True and record.get("status") in ("BROADCAST_ACCEPTED", "CONFIRMED_TESTNET", "MEMPOOL_OBSERVED") and signed:
            result["raw_tx_hex"] = signed["raw_tx_hex"]
    return result
