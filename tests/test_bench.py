import json
import subprocess
import unittest
from unittest.mock import patch

import bench
import judge
from suite import TASKS


class Benchmark(unittest.TestCase):
    def test_suite(self):
        self.assertEqual(len(TASKS), 35)
        self.assertEqual(set(bench.load("reference.json")), set(TASKS))
        for case in TASKS.values():
            self.assertEqual(case["source"].count("HOLE"), 1)
            if case["previous"]:
                self.assertEqual(
                    case["source"].split("law :")[1], case["previous"].split("law :")[1]
                )

    def test_invalid(self):
        for value in [
            "",
            "?",
            "x\naxiom p",
            "x --",
            "ω\r",
            "x\u2028y",
            "x" * 513,
            "where",
            "unproved",
            "steps 10",
            {},
            1,
        ]:
            self.assertEqual(judge.check("HOLE", value), {"status": "invalid"})

    def test_bad_submission(self):
        for answers in [{}, [], dict.fromkeys([*TASKS, "extra"])]:
            with self.assertRaises(ValueError):
                bench.evaluate(answers, {})
        with self.assertRaises(ValueError):
            json.loads('{"x":1,"x":2}', object_pairs_hook=bench.unique)

    def test_fails_closed(self):
        with patch("judge.subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess([], 0, b"")
            with self.assertRaises(ValueError):
                judge.check("HOLE", "refl")
            for code, expected in [
                (1, "refused"),
                (2, "error"),
                (3, "unknown"),
                (-9, "error"),
            ]:
                run.return_value = subprocess.CompletedProcess([], code, b"")
                self.assertEqual(judge.check("HOLE", "refl")["status"], expected)
            run.side_effect = subprocess.TimeoutExpired("antt", 1)
            self.assertEqual(judge.check("HOLE", "refl")["status"], "timeout")

    def test_replay_mutations(self):
        result = bench.evaluate(dict.fromkeys(TASKS), {})
        for key in ("status", "source", "code"):
            altered = dict(result, rows=dict(result["rows"], split={key: "changed"}))
            with self.assertRaises(ValueError):
                bench.replay(altered, {})
        with self.assertRaises(ValueError):
            bench.replay(dict(result, suite="changed"), {})
        with self.assertRaises(ValueError):
            bench.replay(result, {"binary": "changed"})

    def test_pilot(self):
        runs = {
            p.stem: bench.load(p)
            for p in sorted((bench.ROOT / "runs").glob("[ab]-*.json"))
        }
        for name, run in runs.items():
            self.assertEqual(
                run["answers"], bench.load("submissions/" + name + ".json")
            )
            self.assertEqual(run["suite"], bench.digest(TASKS))
        self.assertEqual(
            bench.board(runs), (bench.ROOT / "runs/leaderboard.md").read_text()
        )
        changed = [
            k
            for k in TASKS
            if runs["b-first"]["answers"][k] != runs["b-revised"]["answers"][k]
        ]
        self.assertEqual(changed, ["front"])
