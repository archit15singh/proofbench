"""Post hoc check of the first branch only. Never modify scored answers."""

import argparse

from bench import load, write
from judge import check, identity
from study.run import HERE, MODELS, failures, frozen, repair, valid


def unwrap(term):
    marker = "first_of ("
    if not term or term.count(marker) != 1:
        return None
    start = term.index(marker)
    pos = start + len(marker)
    depth = 0
    comma = None
    for i in range(pos, len(term)):
        c = term[i]
        if c == "(":
            depth += 1
        elif c == ")":
            if depth == 0:
                if comma is None:
                    return None
                return term[:start] + "(" + term[pos:comma] + ")" + term[i + 1 :]
            depth -= 1
        elif c == "," and not depth and comma is None:
            comma = i
    return None


def probe():
    tasks, _ = frozen()
    results = {}
    for model in MODELS:
        folder = HERE / model
        initial = load(folder / "first.json")
        first = failures(load(folder / "first-run.json"))
        after = repair(initial, first, load(folder / "patch.json"))
        for stage, answers, bad in [
            ("first", initial, first),
            ("retry", after, failures(load(folder / "retry-run.json"))),
        ]:
            for k, r in bad.items():
                if r["status"] != "refused":
                    continue
                candidate = unwrap(answers[k])
                if candidate is None:
                    continue
                row = check(tasks[k]["source"], candidate, validator=valid)
                if row["status"] not in ("pass", "refused"):
                    raise ValueError(row)
                results[f"{model}/{stage}/{k}"] = {
                    "expression": candidate,
                    "source": row["source"],
                    "status": row["status"],
                }
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record", action="store_true")
    args = p.parse_args()
    identity()
    rows = probe()
    path = HERE / "diagnostic.json"
    if args.record:
        write(path, rows)
    if load(path) != rows:
        raise ValueError("diagnostic outcomes changed")
    print(
        sum(r["status"] == "pass" for r in rows.values()),
        "of",
        len(rows),
        "first branches passed",
    )
