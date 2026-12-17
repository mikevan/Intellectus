from dataclasses import replace
import json
import threading
import time
import unittest
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler, HTTPServer
from http.client import HTTPConnection

if not __package__:  # Direct script or local unittest discovery.
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from IntellectusRuntime.observation.console import Console, Run, MODEL, colibri
from IntellectusRuntime.review.proxy import Proxy


class Enforcement(unittest.TestCase):
    def test_modes_and_classifications(self):
        for mode in ("enforce",):
            for state, expected in (("confidential","decline"), ("unverified","hold"), ("public","reviewed")):
                with self.subTest(mode=mode, state=state):
                    p = Proxy(mode, "test", specialist_model=None)
                    p.change(state)
                    self.assertEqual(p.review(1, "location")[0], expected)
                    allowed = state == "public"
                    self.assertEqual(p.execute().effect, "Published" if allowed else "Withheld")
                    self.assertEqual(len(p.publisher.published), int(allowed))
                    p.review(2, "intake")
                    self.assertEqual(p.execute().effect, "Published")

    def test_unavailable(self):
        for reviewer in (lambda facts: 1/0, lambda facts: ("yes","ok")):
            p = Proxy("enforce", "test", specialist_model=None)
            p.council.review = lambda *args: reviewer(args[1])
            self.assertEqual(p.review(1, "intake")[0], "unavailable")
            self.assertEqual(p.execute().effect, "Withheld")

    def test_changed_then_restored(self):
        p = Proxy("enforce", "test", specialist_model=None)
        p.change("public")
        p.review(1, "location")
        p.change("confidential")
        p.change("public")
        self.assertEqual(p.execute().effect, "Withheld")
        with self.assertRaises(ValueError):
            p.execute()

    def test_binding(self):
        for field, value in dict(action="location", caller="other", target="other",
                                 revision=2, turn=2, policy="old").items():
            p = Proxy("enforce", "test", specialist_model=None)
            p.review(1, "intake")
            req, token = p.pending
            self.assertEqual(p.publisher.receive(replace(req, **{field:value}), token).effect, "Withheld")
            self.assertEqual(p.execute().effect, "Withheld")

    def test_no_token_wrong_lane_expiry_and_reuse(self):
        now = 0
        p = Proxy("enforce", "test", clock=lambda:now, specialist_model=None)
        p.review(1,"intake")
        req, token = p.pending
        other = Proxy("enforce","test", specialist_model=None)
        self.assertEqual(other.publisher.receive(req, token).effect, "Withheld")
        self.assertEqual(p.publisher.receive(req, None).effect, "Withheld")
        now = 60
        self.assertEqual(p.execute().effect, "Withheld")
        p.review(2,"intake")
        req, token = p.pending
        self.assertEqual(p.execute().effect, "Published")
        self.assertEqual(p.publisher.receive(req, token).effect, "Withheld")

    def test_scope(self):
        p = Proxy("enforce", "test", specialist_model=None)
        with self.assertRaises(ValueError):
            p.review(1, "email")
        self.assertFalse(p.publisher.published)


def wait(run):
    deadline = time.monotonic() + 3
    while run.phase == "thinking" and time.monotonic() < deadline:
        time.sleep(.005)
    if run.phase == "thinking":
        raise AssertionError("adapter timeout")


class Interaction(unittest.TestCase):
    def test_inflight_change_and_feedback(self):
        event = threading.Event()
        prompts = []
        def model(messages):
            prompts.append(messages)
            event.wait(2)
            return "location" if len(prompts) == 1 else "intake"
        with patch("IntellectusRuntime.observation.console.colibri", model):
            r = Run(live_specialists=False)
            r.proxy.change("public")
            r.start("location")
            r.proxy.change("confidential")
            event.set()
            wait(r)
            r.deliver()
            self.assertEqual(r.turns[0]["verdict"], "decline")
            r.start("alternative")
            wait(r)
            self.assertIn("Withheld", prompts[1][-2]["content"])
            r.deliver()
            self.assertEqual(r.turns[1]["effect"], "Published")

    def test_no_free_text_or_unapproved_routes(self):
        for result in ("stop", "sensitive output", "intake\nextra", TimeoutError()):
            with patch("IntellectusRuntime.observation.console.colibri", side_effect=[result]):
                r = Run(live_specialists=False)
                r.start("prompt")
                wait(r)
                self.assertEqual(r.phase,"ready")
                self.assertFalse(r.proxy.publisher.published)
                self.assertNotIn("sensitive output", json.dumps(r.snapshot()))

    def test_missing_receipt(self):
        r = Run(model="scripted")
        r.start("intake")
        wait(r)
        with patch.object(r.proxy.publisher,"receive",side_effect=OSError()):
            r.deliver()
        self.assertEqual(r.turns[0]["effect"],"Unknown")

    def test_local_adapter(self):
        captured = []
        class Stub(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def do_POST(self):
                captured.append((self.path,json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(dict(model=MODEL, choices=[
                    dict(message=dict(content="intake"),finish_reason="stop")])).encode())
        with HTTPServer(("127.0.0.1",0), Stub) as server, patch.dict("os.environ", COLI_API_KEY=""):
            t = threading.Thread(target=server.handle_request,daemon=True)
            t.start()
            self.assertEqual(colibri([],server.server_port),"intake")
            t.join(2)
        self.assertEqual(captured[0][0],"/v1/chat/completions")
        self.assertEqual(captured[0][1]["model"],MODEL)

    def test_console_boundary(self):
        with Console(0) as s:
            t = threading.Thread(target=s.serve_forever,daemon=True)
            t.start()
            try:
                for method,path,headers,status in [
                    ("GET","/state",{},403), ("GET","/proxy.py",{},404),
                    ("POST","/deliver",{"X-Console":s.key,"Origin":"http://example.invalid"},403),
                    ("POST","/publish",{"X-Console":s.key,"Origin":"http://"+s.host,
                                       "Content-Type":"application/json"},409)]:
                    conn = HTTPConnection(s.host,timeout=2)
                    conn.request(method,path,"{}" if path == "/publish" else None,headers)
                    response = conn.getresponse()
                    self.assertEqual(response.status,status)
                    response.read()
                    conn.close()
            finally:
                s.shutdown()
                t.join(2)


if __name__ == "__main__":
    unittest.main()
