"""Lưu kết quả lệnh thật; không tạo/sửa số PASS thủ công, không broadcast."""
from datetime import datetime, timezone
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run():
    output = ROOT / "docs" / "validation"
    output.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    record = dict(timestamp=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
                  platform=platform.system(), mode="OFFLINE_TEST / HTTP_MOCK",
                  versions={name: importlib.metadata.version(name) for name in ("btclib", "ecc", "requests", "pytest")},
                  commands=[])
    commands = [["-m", "pip", "check"], ["main.py", "--help"], ["-m", "pytest", "-q"]]
    with tempfile.TemporaryDirectory(prefix="lab02-validation-") as temporary:
        commands.append(["main.py", "--network", "offline", "--data-dir", temporary, "demo"])
        for index, command in enumerate(commands):
            completed = subprocess.run([sys.executable, *command], cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace")
            display = ["<TEMP_DATA>" if item == temporary else item for item in command]
            text = f"timestamp: {datetime.now(timezone.utc).isoformat()}\ncommand: python {' '.join(display)}\nexit_code: {completed.returncode}\n\n"
            text += completed.stdout + completed.stderr
            filename = f"{stamp}-{index+1}.txt"
            (output / filename).write_text(text.replace(temporary, "<TEMP_DATA>"), encoding="utf-8")
            record["commands"].append(dict(command=display, exit_code=completed.returncode, log=filename))
            print(f"{display}: exit={completed.returncode}; {filename}")
    (output / "latest.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if any(c["exit_code"] for c in record["commands"]) else 0


if __name__ == "__main__":
    raise SystemExit(run())
