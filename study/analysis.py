"""Regenerate the paired comparison from the raw submissions and verdicts."""

import csv
import io
import itertools
from collections import Counter

from bench import load
from study.run import HERE, MODELS, failures, frozen, repair


def accepted(run):
    return {k for k, r in run["rows"].items() if r["status"] == "pass"}


def summarize():
    tasks, _ = frozen()
    first, final = {}, {}
    table = [
        "Model | First | Nat /40 | Int /16 | Fin /14 | List /30 | Recovered | Final | Exact first passes",
        "--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---:",
    ]
    records = {
        k: {"task": k, "law": t["law"], "line": t["start"]} for k, t in tasks.items()
    }
    for model, label in MODELS.items():
        folder = HERE / model
        a = load(folder / "first-run.json")
        b = load(folder / "retry-run.json")
        original = load(folder / "first.json")
        revised = repair(original, failures(a), load(folder / "patch.json"))
        first[model] = old = accepted(a)
        final[model] = new = accepted(b)
        if not old <= new:
            raise ValueError("lost a previously accepted term")
        exact = 0
        for k, t in tasks.items():
            match = original.get(k) == t["reference"] and k in old
            exact += int(match)
            records[k][model + "_first"] = a["rows"][k]["status"]
            records[k][model + "_final"] = b["rows"][k]["status"]
            records[k][model + "_exact"] = int(match)
            records[k][model + "_changed"] = int(original.get(k) != revised.get(k))
        counts = [
            sum(tasks[k]["module"] == g for k in old)
            for g in ("Nat", "Int", "Fin", "List")
        ]
        table.append(
            " | ".join(
                map(
                    str,
                    [
                        label,
                        len(old),
                        *counts,
                        f"{len(new - old)}/{len(tasks) - len(old)}",
                        len(new),
                        exact,
                    ],
                )
            )
        )
    table += [
        "",
        "Exact counts use literal equality to the flattened upstream expression. All module columns show first attempts.",
        "",
        "Pair | Both | Left only | Right only | Neither",
        "--- | ---: | ---: | ---: | ---:",
    ]
    for left, right in itertools.combinations(first, 2):
        x, y = first[left], first[right]
        table.append(
            f"{left} vs {right} | {len(x & y)} | {len(x - y)} | {len(y - x)} | {len(tasks.keys() - (x | y))}"
        )
    for title, results in [("First", first), ("Final", final)]:
        counts = Counter(sum(k in cells for cells in results.values()) for k in tasks)
        table += [
            "",
            title + " pass counts by number of successful models",
            "",
            " · ".join(f"{i} models → {counts[i]} tasks" for i in range(4)),
        ]
    buf = io.StringIO()
    writer = csv.DictWriter(
        buf, fieldnames=next(iter(records.values())).keys(), lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(records.values())
    return {"leaderboard.md": "\n".join(table) + "\n", "paired.csv": buf.getvalue()}


if __name__ == "__main__":
    for name, body in summarize().items():
        (HERE / name).write_text(body, encoding="utf8")
