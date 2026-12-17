import asyncio,json,sys,tempfile,threading,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"hooks"))
from witness_temporal import TemporalRecorder
class TemporalTests(unittest.TestCase):
    def test_nested_overlap_and_failure(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"trace.jsonl"
            with TemporalRecorder(path) as r:
                rendezvous=threading.Barrier(2)
                def worker():
                    with r.span("flow",flow_definition="same-flow",resource="shared"):
                        with r.span("same-action",resource="shared"):
                            rendezvous.wait(timeout=5)
                threads=[threading.Thread(target=worker) for _ in range(2)]
                for t in threads:t.start()
                for t in threads:t.join()
                try:
                    with r.span("failure",flow_definition="failure"):
                        raise ValueError("expected")
                except ValueError:pass
                self.assertEqual(r.errors,0)
            events=[json.loads(x) for x in path.read_text().splitlines()]
            self.assertEqual(len(events),10)
            self.assertEqual([e["sequence"] for e in events],list(range(1,11)))
            starts={e["activity_id"]:e for e in events if e["event"]=="start"}
            ends={e["activity_id"]:e for e in events if e["event"]=="end"}
            self.assertEqual(set(starts),set(ends))
            acts=[e for e in starts.values() if e["activity_type"]=="same-action"]
            self.assertEqual(len({e["flow_instance"] for e in acts}),2)
            self.assertTrue(all(e["parent_activity"]==e["flow_instance"] for e in acts))
            self.assertLess(max(int(e["monotonic_ns"]) for e in acts),min(int(ends[e["activity_id"]]["monotonic_ns"]) for e in acts))
            self.assertTrue(any(e["outcome"]=="throw" for e in ends.values()))
    def test_async_context_and_results(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"trace.jsonl"
            with TemporalRecorder(path) as r:
                async def run():
                    gate=asyncio.Event()
                    async def task():
                        with r.span("async-flow",flow_definition="async"):
                            with r.span("async-action"):
                                gate.set();await asyncio.sleep(0)
                                return 7
                    return await asyncio.gather(task(),task())
                self.assertEqual(asyncio.run(run()),[7,7])
            events=[json.loads(l) for l in path.read_text().splitlines()]
            acts=[e for e in events if e["event"]=="start" and e["activity_type"]=="async-action"]
            self.assertEqual(len({e["flow_instance"] for e in acts}),2)
    def test_internal_profile_observes_segments_not_success(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);source=base/"subject.py"
            source.write_text("def inner():\n return 3\ndef outer():\n return inner()\ndef fail():\n raise ValueError('test')\ndef stream():\n yield 1\n yield 2\n")
            spec=importlib.util.spec_from_file_location("temporal_fixture",source)
            mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
            trace=base/"trace.jsonl"
            with TemporalRecorder(trace) as recorder:
                with recorder.profile_package(base):
                    with recorder.span("root",flow_definition="fixture"):
                        self.assertEqual(mod.outer(),3)
                        try:mod.fail()
                        except ValueError:pass
                        self.assertEqual(list(mod.stream()),[1,2])
                self.assertEqual(recorder.errors,0)
            self.assertIsNone(sys.getprofile())
            events=[json.loads(x) for x in trace.read_text().splitlines()]
            spans={e["activity_id"]:e for e in events if e["event"]=="start"}
            endings={e["activity_id"]:e for e in events if e["event"]=="end"}
            self.assertEqual(set(spans),set(endings))
            self.assertTrue(all(endings[k]["outcome"]=="observed-exit" for k,e in spans.items() if e["activity_type"].startswith("subject.py:")))
            self.assertEqual(sum(e["activity_type"].startswith("subject.py:stream:") for e in spans.values()),3)
if __name__=="__main__":unittest.main()
