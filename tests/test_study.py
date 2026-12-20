import re
import unittest

from judge import TREE
from study.replay import compare
from study.run import frozen, repair, score, valid


class Study(unittest.TestCase):
    @unittest.skipUnless((TREE / "antt").is_dir(), "needs pinned Rattle sources")
    def test_freeze(self):
        cases, files = frozen()
        slots = re.findall(r"HOLE_([A-Za-z]+-\d+)", "\n".join(files.values()))
        self.assertCountEqual(cases.keys(), slots)
        self.assertEqual(len(cases), 100)
        for task in cases.values():
            self.assertTrue(valid(task["reference"]))
            self.assertEqual(task["source"].count("HOLE"), 1)
            lhs = task["source"].splitlines()[-1]
            self.assertEqual(lhs.count("{"), lhs.count("}"))
            raw = (TREE / task["path"]).read_text().splitlines()
            actual = " ".join(x.strip() for x in raw[task["start"] - 1 : task["end"]])
            self.assertEqual(lhs.strip().replace("HOLE", task["reference"]), actual)
        self.assertIn("{n = suc n}", cases["Nat-259"]["source"].splitlines()[-1])

    def test_terms(self):
        for term in [
            "\nrefl",
            "refl\r",
            "refl --",
            "x; y",
            "data X",
            "unproved",
            "x" * 801,
            {},
            "\u2028",
        ]:
            self.assertFalse(valid(term))
        self.assertTrue(valid("get_elem?-eq-none xs (le_of_suc-le-suc h)"))

    def test_patch(self):
        original = {"a": "x", "b": None}
        with self.assertRaises(ValueError):
            repair(original, {"b"}, {"a": "y"})
        self.assertEqual(repair(original, {"b"}, {"b": "p"}), {"a": "x", "b": "p"})
        self.assertIsNone(original["b"])

    def test_skip(self):
        self.assertEqual(score({"a": {}}, {}, {})["rows"]["a"]["status"], "skipped")

    def test_replay(self):
        base = {
            "freeze": "v",
            "submission": "a",
            "tool": {"flags": [], "extensions": [], "rattle": "p"},
            "rows": {"a": {"status": "pass"}},
        }
        compare(base, base)
        for key in ("code", "source", "status"):
            with self.assertRaises(ValueError):
                compare(
                    base, dict(base, rows={"a": {"status": "pass", key: "changed"}})
                )
