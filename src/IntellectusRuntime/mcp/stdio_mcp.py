"""Sequential MCP tools client over newline-delimited UTF-8 JSON-RPC."""
import json
from queue import Empty, Queue
from subprocess import PIPE, Popen
from threading import Thread
from time import monotonic

from IntellectusRuntime.review.tool_proxy import strict_object

VERSION = "2025-06-18"


class RPCError(Exception):
    def __init__(self, code, message, **data):
        self.error = dict(code=code, message=message, **data)
        super().__init__(message)


def encode(value):
    return (json.dumps(value, allow_nan=False, separators=(",", ":")) + "\n").encode()


class Client:
    def __init__(self, command, notify=None, timeout=120):
        self.process = Popen(command, stdin=PIPE, stdout=PIPE)
        self.notify, self.timeout = notify, timeout
        self.queue, self.serial = Queue(), 0
        Thread(target=self._read, daemon=True).start()
        try:
            self.info = self.request("initialize", dict(protocolVersion=VERSION,
                capabilities={}, clientInfo=dict(name="intellectus", version="1")))
            if self.info["protocolVersion"] not in (VERSION, "2025-03-26", "2024-11-05"):
                raise ValueError("Unsupported MCP version")
            self.send("notifications/initialized", {})
        except Exception:
            self.close()
            raise

    def _read(self):
        try:
            while True:
                line = self.process.stdout.readline(16 * 1024 * 1024)
                if not line.endswith(b"\n"):
                    break
                self.queue.put(json.loads(line, object_pairs_hook=strict_object))
        except (ValueError, OSError):
            pass
        finally:
            self.queue.put(None)

    def send(self, method, params, **extra):
        self.process.stdin.write(encode(dict(jsonrpc="2.0", method=method, params=params, **extra)))
        self.process.stdin.flush()

    def request(self, method, params):
        self.serial += 1
        self.send(method, params, id=self.serial)
        end = monotonic() + self.timeout
        while True:
            try:
                msg = self.queue.get(timeout=max(0, end-monotonic()))
            except Empty:
                self.close()
                raise TimeoutError("MCP request timed out")
            if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
                raise ConnectionError("MCP stream interrupted")
            if "id" not in msg and "method" in msg:
                if self.notify:
                    self.notify(msg)
                continue
            if msg.get("id") != self.serial or "method" in msg:
                raise ConnectionError("MCP response mismatch")
            if "error" in msg:
                raise RPCError(**msg["error"])
            return msg["result"]

    def tools(self):
        params, seen, tools = {}, set(), []
        while True:
            page = self.request("tools/list", params)
            tools.extend(page["tools"])
            cursor = page.get("nextCursor")
            if not cursor:
                return tools
            if cursor in seen or len(seen) >= 100:
                raise ValueError("Invalid discovery cursor")
            seen.add(cursor)
            params = {"cursor":cursor}

    def close(self):
        if not self.process.stdin.closed:
            try:
                self.process.stdin.close()
            except OSError:
                pass
            try:
                self.process.wait(timeout=3)
            except TimeoutError:
                self.process.kill()
                self.process.wait()
            self.process.stdout.close()
