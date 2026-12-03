"""Atomic JSON. Secret plaintext chỉ dành cho lab, tách khỏi export."""
import json
import os
from pathlib import Path
import re
import tempfile
import csv
import subprocess

from .models import LabError


def alias_name(alias):
    if not isinstance(alias, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", alias):
        raise LabError("Alias chỉ gồm chữ, số, _ và -, tối đa 64 ký tự.")
    return alias


def read_json(path):
    try:
        path = Path(path)
        if path.stat().st_size > 2_000_000:
            raise LabError("JSON quá lớn.")
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise LabError("Không đọc được JSON; kiểm tra file, không tự reset dữ liệu.") from exc


def protect_private(path):
    os.chmod(path, 0o600)
    if os.name == "nt":
        identity = subprocess.run(["whoami", "/user", "/fo", "csv", "/nh"], capture_output=True, text=True, check=True)
        sid = next(csv.reader(identity.stdout.splitlines()))[-1]
        if not re.fullmatch(r"S-1-[0-9-]+", sid):
            raise LabError("Không xác định được SID để bảo vệ test key.")
        result = subprocess.run(["icacls", str(path), "/inheritance:r", "/grant:r", f"*{sid}:(F)",
                                 "/grant:r", "*S-1-5-18:(F)"], capture_output=True)
        if result.returncode:
            raise LabError("Không thiết lập được ACL cho test key; dừng trước khi ghi secret.")


def write_json(path, value, *, exclusive=False, private=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temp, 0o600)
        if private:
            protect_private(temp)
        if exclusive:
            # Hard link creates destination atomically, refusing overwrite.
            try:
                os.link(temp, path)
            except FileExistsError as exc:
                raise LabError("File/alias đã tồn tại; không ghi đè.") from exc
        else:
            os.replace(temp, path)
        if private:
            os.chmod(path, 0o600)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


class Store:
    def __init__(self, config):
        self.config = config
        self.root = config.directory

    def path(self, category, name):
        if category not in ("public", "drafts", "signatures", "signed", "fixtures", "history", "secrets"):
            raise LabError("Loại storage không hợp lệ.")
        return self.root / category / (alias_name(name) + ".json")

    def save(self, category, name, value, exclusive=False):
        write_json(self.path(category, name), value, exclusive=exclusive, private=category == "secrets")

    def load(self, category, name):
        value = read_json(self.path(category, name))
        if not isinstance(value, dict) or value.get("schema_version") != 1 or value.get("network") != self.config.network:
            raise LabError("Sai schema/network storage.")
        return value

    def list(self, category):
        return [p.stem for p in sorted((self.root / category).glob("*.json"))]
