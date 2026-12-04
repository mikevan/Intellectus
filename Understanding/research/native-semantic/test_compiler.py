"""Compiler boundary tests: authored fixture and explicit malformed controls."""
import copy,json,unittest
from pathlib import Path
from compile_graph import compile_graph,unique_pairs
HERE=Path(__file__).resolve().parent

class CompilerTests(unittest.TestCase):
    def setUp(self):
        self.graph=json.loads((HERE/"fixtures/bounded-inventory.json").read_text())
    def test_deterministic(self):
        self.assertEqual(compile_graph(self.graph),compile_graph(copy.deepcopy(self.graph)))
        self.assertEqual(compile_graph(self.graph)[:4],b"NSR2")
    def test_bad_ref(self):
        self.graph["nodes"][0]["next"]="missing"
        with self.assertRaises(ValueError):compile_graph(self.graph)
    def test_duplicate_id(self):
        self.graph["nodes"][1]["id"]=self.graph["nodes"][0]["id"]
        with self.assertRaises(ValueError):compile_graph(self.graph)
    def test_unknown_field(self):
        self.graph["nodes"][0]["unsupported"]="ignored?"
        with self.assertRaises(ValueError):compile_graph(self.graph)
    def test_boolean_not_numeric(self):
        self.graph["nodes"][1]["rhs"]["value"]=True
        with self.assertRaises(ValueError):compile_graph(self.graph)
    def test_input_cannot_be_written(self):
        self.graph["nodes"][3]["subject"]["source"]="Input"
        with self.assertRaises(ValueError):compile_graph(self.graph)
    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError):json.loads('{"a":1,"a":2}',object_pairs_hook=unique_pairs)
if __name__=="__main__":unittest.main()
