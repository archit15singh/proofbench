"""Run a user-provided, trusted local agent adapter over JSON stdin/stdout."""

import argparse
import json
import subprocess
import tempfile
import time
from pathlib import Path

from bench import board, evaluate, identity, unique, write
from suite import TASKS


def run(command, out, retry, timeout):
    tool = identity()
    out.mkdir(parents=True, exist_ok=False)
    request = {
        "instruction": "Replace each HOLE with one AnTT expression up to 512 characters. Return one JSON object mapping every requested task to its expression or null. No markdown.",
        "tasks": TASKS,
    }
    answers = {}
    reports = {}
    for turn in range(1, 3 if retry else 2):
        label = f"round-{turn}"
        write(out / (label + "-request.json"), request)
        with tempfile.TemporaryDirectory() as directory:
            start = time.monotonic()
            response = subprocess.run(
                command,
                input=json.dumps(request, ensure_ascii=False).encode(),
                stdout=subprocess.PIPE,
                cwd=directory,
                check=True,
                timeout=timeout,
            )
            elapsed = round((time.monotonic() - start) * 1000)
        patch = json.loads(response.stdout, object_pairs_hook=unique)
        if not isinstance(patch, dict) or set(patch) != set(request["tasks"]):
            raise ValueError("agent must answer exactly the requested task IDs")
        answers.update(patch)
        report = evaluate(answers.copy(), tool)
        report["agent_ms"] = elapsed
        reports[label] = report
        write(out / (label + ".json"), report)
        retry_keys = [
            k
            for k, r in report["rows"].items()
            if r["status"] in ("refused", "invalid", "skipped")
        ]
        if not retry_keys:
            break
        request = {
            "instruction": request["instruction"],
            "tasks": {
                k: dict(TASKS[k], attempt=answers[k], feedback=report["rows"][k])
                for k in retry_keys
            },
        }
    print(board(reports))
    (out / "leaderboard.md").write_text(board(reports))
    return reports


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retry", action="store_true")
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("out", type=Path)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not args.command:
        parser.error("supply an adapter executable")
    run(args.command, args.out, args.retry, args.timeout)
