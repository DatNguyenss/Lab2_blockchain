"""Loopback-only wallet workspace and visual demo using the existing Bitcoin core."""
import json
import secrets
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from uuid import uuid4
from urllib.parse import urlsplit, parse_qs

from btclib.script.script import serialize

from . import multisig, p2pkh
from .config import Config
from .models import LabError, UTXO, integer
from .service import LabService
from .transaction import build, decode
from .script_engine import verify
from .wallet import create_wallet, load_key, multisig_info
from .workbench import Workbench


class DemoSession:
    def __init__(self, data_root):
        self.data_root = Path(data_root)
        self.reset()

    def reset(self):
        # New local namespace; never delete or overwrite an earlier session's keys.
        self.service = LabService(Config("offline", self.data_root / uuid4().hex))
        self.wallets = {}
        self.vault = None
        self.cases = {kind: dict(utxo=None, draft=None, signed=None, partials={}, result=None)
                      for kind in ("p2pkh", "multisig")}

    def snapshot(self):
        return dict(mode="OFFLINE_TEST", wallets=self.wallets, vault=self.vault,
                    cases=self.cases)

    def action(self, action, kind="p2pkh", **values):
        if kind not in self.cases:
            raise LabError("Loại demo không hợp lệ.")
        if action == "reset":
            self.reset()
            return self.snapshot()
        if action == "setup":
            for alias in ("alice", "bob"):
                if alias not in self.wallets:
                    self.wallets[alias] = create_wallet(self.service.store, alias)
            self.vault = multisig_info(self.wallets["alice"]["public_key_hex"],
                                      self.wallets["bob"]["public_key_hex"], "offline")
            return self.snapshot()
        if not self.vault:
            raise LabError("Hãy tạo ví Alice và Bob trước.")
        case = self.cases[kind]
        sender = self.wallets["alice"] if kind == "p2pkh" else self.vault
        if action == "fund":
            value = integer(values.get("value", 100000), "Giá trị UTXO", 1000, 10000000)
            # Select this exact fixture, even if other funding fixtures already exist.
            utxos = self.service.backend.fund(sender["address"], value)
            u = next(u for u in utxos if u.value_sat == value)
            case.update(utxo=u.to_dict(), draft=None, signed=None, partials={}, result=None)
        elif action == "build":
            if not case["utxo"]:
                raise LabError("Hãy cấp UTXO mô phỏng trước.")
            amount = integer(values.get("amount", 60000), "Số tiền gửi", 546, 10000000)
            rate = integer(values.get("rate", 2), "Phí sat/vB", 1, 100)
            draft = build("offline", [UTXO(**case["utxo"])], sender["address"],
                          self.wallets["bob"]["address"], amount, rate,
                          sender.get("redeem_script_hex"))
            case.update(draft=draft, signed=None, partials={}, result=None)
        else:
            draft = case["draft"]
            if not draft:
                raise LabError("Hãy tạo giao dịch trước.")
            if action in ("sign_a", "sign_b"):
                alias = "alice" if action == "sign_a" else "bob"
                if kind == "p2pkh" and alias != "alice":
                    raise LabError("P2PKH này chỉ Alice có quyền ký.")
                self.service.validate_funding(draft)
                scalar = load_key(self.service.store, alias)
                if kind == "p2pkh":
                    case["signed"] = p2pkh.sign(draft, scalar, "offline")
                else:
                    case["partials"][alias] = multisig.sign(draft, scalar, "offline")
                    case["signed"] = None
                case["result"] = None
            elif action == "combine":
                if kind != "multisig":
                    raise LabError("Chỉ multisig cần ghép chữ ký.")
                case["signed"] = multisig.combine(draft, list(case["partials"].values()), "offline")
                case["result"] = None
            elif action == "missing":
                if kind != "multisig" or len(case["partials"]) != 1:
                    raise LabError("Hãy ký bằng đúng một người để thử tình huống thiếu chữ ký.")
                tx = decode(draft["unsigned_tx_hex"])
                partial = next(iter(case["partials"].values()))
                tx.vin[0].script_sig = serialize(["OP_0", bytes.fromhex(partial["signature_hex"]),
                                                bytes.fromhex(draft["redeem_script_hex"])])
                case["result"] = dict(scenario="missing", title="Thử chi tiêu với 1/2 chữ ký",
                                      verification=verify(tx, UTXO(**draft["prevouts"][0]), True))
            elif action in ("verify", "tamper"):
                if not case["signed"]:
                    raise LabError("Hãy ký/finalize giao dịch trước.")
                if action == "verify":
                    result = self.service.verify_signed(draft, case["signed"], True)
                else:
                    tx = decode(case["signed"]["raw_tx_hex"])
                    tx.vout[0] = replace(tx.vout[0], value=tx.vout[0].value - 1)
                    result = verify(tx, UTXO(**draft["prevouts"][0]), True)
                case["result"] = dict(scenario=action, title="Giao dịch gốc" if action == "verify"
                                      else "Bản sao: giảm output Bob 1 sat sau khi ký", verification=result)
            else:
                raise LabError("Thao tác không được hỗ trợ.")
        return self.snapshot()


def make_server(port=8501, data_root=Path("data"), workbench=None):
    session = DemoSession(Path(data_root) / "web-demo")
    workspace = workbench or Workbench(data_root)
    token = secrets.token_urlsafe(32)
    static = Path(__file__).resolve().parent.parent / "web"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def reply(self, status, content, content_type="application/json; charset=utf-8"):
            body = content if isinstance(content, bytes) else json.dumps(content, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(body)

        def local_request(self):
            hosts = {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}
            return self.headers.get("Host") in hosts

        def do_GET(self):
            if not self.local_request():
                return self.reply(403, dict(error="Chỉ truy cập qua localhost."))
            if self.path == "/api/state":
                return self.reply(200, dict(state=session.snapshot(), token=token))
            url = urlsplit(self.path)
            if url.path == "/api/work/state":
                try:
                    query = parse_qs(url.query)
                    state = workspace.snapshot(query.get("network", ["testnet4"])[0],
                                               query.get("draft", [None])[0])
                    return self.reply(200, dict(state=state, token=token))
                except (LabError, OSError, ValueError, TypeError, KeyError):
                    return self.reply(400, dict(error="Không đọc được workspace; kiểm tra network/draft đã chọn."))
            files = {"/": ("workbench.html", "text/html; charset=utf-8"),
                     "/demo": ("index.html", "text/html; charset=utf-8"),
                     "/workbench.js": ("workbench.js", "text/javascript; charset=utf-8"),
                     "/workbench.css": ("workbench.css", "text/css; charset=utf-8"),
                     "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                     "/style.css": ("style.css", "text/css; charset=utf-8")}
            if self.path not in files:
                return self.reply(404, dict(error="Không tìm thấy."))
            filename, mime = files[self.path]
            self.reply(200, (static / filename).read_bytes(), mime)

        def do_POST(self):
            origin = self.headers.get("Origin")
            if (not self.local_request() or self.headers.get("X-Demo-Token") != token
                    or (origin and origin != "http://" + self.headers.get("Host", ""))):
                return self.reply(403, dict(error="Yêu cầu không hợp lệ; tải lại trang localhost."))
            if self.path not in ("/api/action", "/api/work/action"):
                return self.reply(404, dict(error="Không tìm thấy."))
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 2_000_000:
                    raise LabError("Yêu cầu quá lớn hoặc trống.")
                data = json.loads(self.rfile.read(size))
                if not isinstance(data, dict):
                    raise LabError("Cần dữ liệu JSON dạng object.")
                response = workspace.action(**data) if self.path == "/api/work/action" else dict(state=session.action(**data))
                self.reply(200, response)
            except LabError as exc:
                self.reply(400, dict(error=str(exc)))
            except (ValueError, TypeError, KeyError, OSError):
                self.reply(400, dict(error="Dữ liệu/thao tác không hợp lệ; kiểm tra bước trước."))

    return HTTPServer(("127.0.0.1", port), Handler)


def serve(port, data_root):
    server = make_server(port, data_root)
    print(f"Lab 02 workspace: http://localhost:{server.server_port}", flush=True)
    print(f"Workspace: {Path(data_root).resolve()} — chọn mạng trên giao diện. Ctrl+C để dừng.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
