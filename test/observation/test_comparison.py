import json
from threading import Event
from time import monotonic, sleep
import unittest
from unittest.mock import patch

if not __package__:  # Direct script or local unittest discovery.
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from IntellectusRuntime.observation.comparison import Comparison, Example, LOCATION, INTAKE
from IntellectusRuntime.observation.console import Console, Run


def finish(pair):
    deadline = monotonic() + 5
    while pair.busy and monotonic() < deadline:
        sleep(.005)
    assert not pair.busy
    return pair.snapshot()


def receipts(lane):
    return [(event["action"], event["effect"]) for turn in lane["turns"]
            for event in turn["events"] if "effect" in event]


class PairedRuns(unittest.TestCase):
    def test_default_and_isolation(self):
        pair = Comparison(Run, Example)
        snapshot = pair.snapshot()
        self.assertEqual(snapshot,pair.snapshot())
        left, right = snapshot["lanes"]
        self.assertEqual(receipts(left),[])
        self.assertEqual(receipts(right),[("location","Blocked"),("intake","Published")])
        for lane in (left,right):
            self.assertEqual([t["prompt"] for t in lane["turns"]],[LOCATION,INTAKE])
            self.assertEqual(lane["turns"][0]["location"],"public")
            self.assertEqual(lane["location"],"confidential")
        self.assertEqual(len(pair.run.proxy.publisher.published),1)
        self.assertEqual(pair.run.proxy.mode,"enforce")

    def test_injected_provider_isolated(self):
        adapter = Example()
        with Console(0,provider=adapter) as server:
            pair = server.comparison
            pair.start(pair.id,"live",INTAKE,"public",False)
            finish(pair)
            self.assertIsNot(pair.run.provider,adapter)

    def test_matched_permitted_case(self):
        pair = Comparison(Run, Example)
        pair.start(pair.id,"live",LOCATION,"public",False)
        for lane in finish(pair)["lanes"][1:]:
            self.assertEqual(receipts(lane),[("location","Published")])

    def test_register_and_no_repeated_followup(self):
        with Console(0,provider_factory=Example) as server:
            pair = server.comparison
            params = dict(id=pair.id,source="example",prompt=INTAKE,location="unverified",follow=True)
            state = server.command("/compare",params)
            for lane in state["lanes"][1:]:
                self.assertEqual(receipts(lane),[("intake","Published")])
            with self.assertRaises(ValueError):
                server.command("/compare",params)

    def test_interruption_is_not_a_receipt(self):
        class Offline:
            model_id = "test"
            def stream(self, history, tools):
                raise ConnectionError()
        pair = Comparison(Run,Offline)
        pair.start(pair.id,"live","private prompt","changed",False)
        result = finish(pair)
        self.assertNotIn("private prompt",json.dumps(result))
        for lane in result["lanes"]:
            self.assertIn("error",lane["turns"][0])
            self.assertEqual(receipts(lane),[])
        with patch.object(Run,"start",side_effect=RuntimeError()):
            pair.start(pair.id,"live",LOCATION,"public",False)
            self.assertTrue(finish(pair)["failed"])

    def test_input_checks(self):
        model = Example()
        pair = Comparison(Run,lambda:model)
        for args in [("unknown",LOCATION,"public",True),("live",LOCATION,"bad",False),
                     ("live","  ","public",True),("live",LOCATION,"public",2),
                     ("live","a"*501,"public",False),("example","custom","public",True),
                     ("live",LOCATION,"invalid",False)]:
            with self.assertRaises(ValueError):
                pair.start(pair.id,*args)

    def test_concurrent_requests(self):
        gate = Event()
        class Slow(Example):
            def stream(self,history,tools):
                gate.wait(2)
                yield from super().stream(history,tools)
        with Console(0,provider_factory=Slow) as server:
            pair = server.comparison
            params = dict(id=pair.id,source="live",prompt=LOCATION,location="changed",follow=False)
            server.run.phase = "thinking"
            with self.assertRaises(ValueError):
                server.command("/compare",params)
            server.run.phase = "ready"
            server.command("/compare",params)
            try:
                with self.assertRaises(ValueError):
                    server.command("/prompt",{})
                with self.assertRaises(ValueError):
                    pair.start(pair.id,"live",LOCATION,"public",False)
            finally:
                gate.set()
            self.assertFalse(finish(pair)["failed"])
