"""Run from repo root with python3 -m study.run."""

import argparse
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bench import digest, load, write
from judge import ROOT, check, identity, sha
from study.extract import BASE, inputs, manifest

HERE = ROOT / "study"
MODELS = {"astra": "GPT-6.3 Astra", "sol": "GPT-6.2 Sol", "luna": "GPT-5.6 Luna"}
FROZEN = "4fc68197447fef2cfda629e8b0e526c7c4d33aa2a124395c001e22f929b81d5d"


def frozen():
    path = HERE / "freeze.json"
    if sha(path.read_bytes()) != FROZEN or manifest() != load(path):
        raise ValueError("frozen input mismatch")
    return inputs()


def valid(term):
    return (
        isinstance(term, str)
        and 0 < len(term) <= 800
        and term.isprintable()
        and term.strip()
        and "--" not in term
        and ";" not in term
        and not re.search(
            r"(?<!\S)(?:axiom|axioms|postulate|where|unproved|from|use|pub|data|abbrev|steps|mod)(?!\S)",
            term,
        )
    )


def score(cases, answers, tool):
    if not isinstance(answers, dict) or set(answers) - cases.keys():
        raise ValueError("invalid task IDs")

    def one(k):
        term = answers.get(k)
        if term is None:
            return {"status": "skipped"}
        row = check(cases[k]["source"], term, validator=valid)
        if row["status"] == "error":
            raise RuntimeError(row)
        if row["status"] == "pass":
            row.pop("log")
        return row

    with ThreadPoolExecutor(4) as pool:
        rows = dict(zip(cases, pool.map(one, cases)))
    return {"freeze": FROZEN, "tool": tool, "submission": digest(answers), "rows": rows}


def failures(report):
    return {
        k: {"status": r["status"], "log": r.get("log", "")}
        for k, r in report["rows"].items()
        if r["status"] != "pass"
    }


def repair(answers, failed, patch):
    if not isinstance(patch, dict) or set(patch) != set(failed):
        raise ValueError("patch must cover precisely the unsuccessful tasks")
    return answers | patch


def control(cases, label):
    if label == "reference":
        return {k: c["reference"] for k, c in cases.items()}
    return dict.fromkeys(cases, {"reflexivity": "refl", "portfolio": BASE}[label])


def audit(cases, tool, out):
    for label in ("reference", "reflexivity", "portfolio"):
        result = score(cases, control(cases, label), tool)
        expected = "pass" if label == "reference" else "refused"
        for k, row in result["rows"].items():
            if row["status"] != expected:
                raise ValueError((label, k, row))
        write(out / (label + ".json"), result)
        print(label, len(cases), expected, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    for cmd in ("export", "audit"):
        commands.add_parser(cmd).add_argument("out", type=Path)
    for cmd in ("first", "retry"):
        q = commands.add_parser(cmd)
        q.add_argument("directory", type=Path)
    args = p.parse_args()
    cases, files = frozen()
    if args.command == "export":
        args.out.mkdir(parents=True, exist_ok=False)
        for name, data in files.items():
            (args.out / name).write_text(data, encoding="utf8")
        (args.out / "PROMPT.md").write_bytes((HERE / "PROMPT.md").read_bytes())
        return
    tool = identity()
    if args.command == "audit":
        args.out.mkdir(parents=True, exist_ok=False)
        audit(cases, tool, args.out)
        return
    folder = args.directory
    answers = load(folder / "first.json")
    for name, data in files.items():
        if (folder / name).read_bytes() != data.encode():
            raise ValueError(name + " changed")
    if args.command == "retry":
        first = load(folder / "first-run.json")
        if (
            first["submission"] != digest(answers)
            or first["tool"] != tool
            or first["freeze"] != FROZEN
        ):
            raise ValueError("first round changed")
        answers = repair(answers, failures(first), load(folder / "patch.json"))
    result = score(cases, answers, tool)
    write(folder / (args.command + "-run.json"), result)
    if args.command == "first":
        write(folder / "feedback.json", failures(result))
        (folder / "RETRY.md").write_bytes((HERE / "RETRY.md").read_bytes())
    print(folder, args.command, len(cases) - len(failures(result)), flush=True)


if __name__ == "__main__":
    main()
