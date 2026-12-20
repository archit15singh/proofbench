"""ProofBench. Score a complete set of proof expressions with Rattle's AnTT."""

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from judge import ROOT, check, identity, sha
from suite import TASKS


def digest(obj):
    return sha(json.dumps(obj, sort_keys=True).encode())


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON keys")
    return result


def load(path):
    return json.loads(Path(path).read_text(encoding="utf8"), object_pairs_hook=unique)


def write(path, value):
    Path(path).write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )


def evaluate(answers, tool, old=False):
    cases = {k: t for k, t in TASKS.items() if not old or t["previous"]}
    if not isinstance(answers, dict) or set(answers) != set(cases):
        raise ValueError(
            "submission must contain exactly one entry per task. Use null for a skip"
        )

    def score(key):
        text = cases[key]["previous" if old else "source"]
        if answers[key] is None:
            return {"status": "skipped"}
        return check(text, answers[key])

    with ThreadPoolExecutor(3) as pool:
        rows = dict(zip(cases, pool.map(score, cases)))
    if any(row["status"] == "error" for row in rows.values()):
        raise RuntimeError(
            next(r["log"] for r in rows.values() if r["status"] == "error")
        )
    return {
        "suite": digest(TASKS),
        "tool": tool,
        "previous": old,
        "answers": answers,
        "rows": rows,
    }


def controls(tool):
    references = load(ROOT / "reference.json")
    starters = {k: t["starter"] for k, t in TASKS.items()}
    old = {k: v for k, v in starters.items() if TASKS[k]["previous"]}
    reports = {}
    for name, answers, expected in [
        ("reference", references, "pass"),
        ("starter", starters, "refused"),
        ("previous", old, "pass"),
    ]:
        result = evaluate(answers, tool, name == "previous")
        for key, row in result["rows"].items():
            if row["status"] != expected:
                raise ValueError(f"{name}/{key} expected {expected}, saw {row}")
        reports[name] = result
        print(name, len(answers), expected)
    return reports


def replay(report, tool):
    if report["suite"] != digest(TASKS):
        raise ValueError("suite changed")
    if report["tool"] != tool:
        raise ValueError("toolchain differs, rescore answers as a new run")
    fresh = evaluate(report["answers"], tool, report["previous"])
    if set(fresh["rows"]) != set(report["rows"]):
        raise ValueError("task set differs")
    for key, row in fresh["rows"].items():
        for field in ("status", "code", "source"):
            if row.get(field) != report["rows"][key].get(field):
                raise ValueError(f"{key} {field} differs")
    return fresh


def board(runs):
    groups = list(dict.fromkeys(t["group"] for t in TASKS.values()))
    lines = [
        " | ".join(["Run", *groups, "Total"]),
        " | ".join(["---"] * (len(groups) + 2)),
    ]
    for name, run in runs.items():

        def tally(group, run=run):
            keys = [k for k, t in TASKS.items() if not group or t["group"] == group]
            return (
                f"{sum(run['rows'][k]['status'] == 'pass' for k in keys)}/{len(keys)}"
            )

        lines.append(" | ".join([name, *map(tally, groups), tally(None)]))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("export").add_argument("path")
    commands.add_parser("audit")
    commands.add_parser("pilot").add_argument("directory", type=Path)
    score = commands.add_parser("score")
    score.add_argument("submission")
    score.add_argument("output")
    commands.add_parser("replay").add_argument("paths", nargs="+")
    args = parser.parse_args()
    if args.command == "export":
        write(args.path, TASKS)
        return
    tool = identity()
    if args.command == "audit":
        controls(tool)
    elif args.command == "pilot":
        out = args.directory
        out.mkdir(parents=True, exist_ok=True)
        for name, report in controls(tool).items():
            write(out / (name + ".json"), report)
        runs = {}
        for path in sorted((ROOT / "submissions").glob("*.json")):
            result = evaluate(load(path), tool)
            runs[path.stem] = result
            write(out / path.name, result)
        print(board(runs))
        (out / "leaderboard.md").write_text(board(runs))
    elif args.command == "score":
        result = evaluate(load(args.submission), tool)
        write(args.output, result)
        print(board({"candidate": result}))
    else:
        for path in args.paths:
            fresh = replay(load(path), tool)
            print(path, len(fresh["rows"]), "matched")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, KeyError, ValueError) as error:
        sys.exit(str(error))
