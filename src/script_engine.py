from btclib.script.engine import verify_input
from btclib.script.engine.flags import ScriptFlag as F
from btclib.tx import TxOut
from btclib.script.script import OP_CODE_NAME_FROM_INT
from .models import VerificationResult

FLAGS = F.P2SH | F.DERSIG | F.NULLDUMMY | F.STRICTENC | F.LOW_S | F.SIGPUSHONLY | F.CLEANSTACK | F.MINIMALDATA
CHECKS = ["P2SH", "DERSIG", "NULLDUMMY", "STRICTENC", "LOW_S", "SIGPUSHONLY", "CLEANSTACK", "MINIMALDATA"]


def verify(tx, utxo, trace=False):
    steps = []
    phase = [0]
    def observe(index, opcode, executing, stack, altstack):
        phases = ["scriptSig", "scriptPubKey", "redeemScript"]
        name = "END" if opcode is None else OP_CODE_NAME_FROM_INT.get(opcode, f"PUSH({opcode})")
        steps.append(dict(phase=phases[min(phase[0], 2)], index=index, opcode=name, executing=executing,
                          stack_before=[x.hex() for x in stack], altstack=[x.hex() for x in altstack]))
        if opcode is None:
            phase[0] += 1
    try:
        verify_input([TxOut(utxo.value_sat, utxo.script_pubkey_hex)], tx, 0, FLAGS,
                     step=observe if trace else None)
        result = VerificationResult(True, "LOCAL_SCRIPT", None,
                                    "Script hợp lệ cục bộ; chưa chứng minh UTXO unspent/node accepted.")
    except (ValueError, IndexError, TypeError) as exc:
        code = getattr(exc, "code", None)
        result = VerificationResult(False, "LOCAL_SCRIPT", str(code or type(exc).__name__),
                                    "Script bị từ chối; xem mã lỗi verifier. Không suy đoán opcode nếu chưa xác định.")
    # Callback snapshots come from the real btclib engine before each opcode.
    for i, item in enumerate(steps):
        item["stack_after"] = steps[i+1]["stack_before"] if i+1 < len(steps) and item["phase"] == steps[i+1]["phase"] else None
        item["check_result"] = "snapshot" if i+1 < len(steps) else ("PASS" if result.ok else "FAIL")
    return dict(**result.to_dict(), checks=CHECKS,
                trace_label="Educational trace; snapshots từ btclib, không phải Bitcoin Core consensus engine; stack đáy → đỉnh (top cuối).",
                trace=steps)
