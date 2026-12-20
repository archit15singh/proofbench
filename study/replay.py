"""Recheck every archived row, allowing a new build of the same pinned verifier."""

from bench import load
from judge import identity
from study.analysis import summarize
from study.run import HERE, MODELS, control, failures, frozen, repair, score


def compare(saved, current):
    for key in ("freeze", "submission"):
        if saved[key] != current[key]:
            raise ValueError("changed " + key)
    for key in ("flags", "extensions", "rattle"):
        if saved["tool"][key] != current["tool"][key]:
            raise ValueError("changed " + key)
    if saved["rows"].keys() != current["rows"].keys():
        raise ValueError("changed task set")
    for k, row in current["rows"].items():
        for field in ("source", "status", "code"):
            if row.get(field) != saved["rows"][k].get(field):
                raise ValueError(f"{k} {field} did not reproduce")


def recheck():
    tasks, _ = frozen()
    tool = identity()
    for label in ("reference", "reflexivity", "portfolio"):
        report = score(tasks, control(tasks, label), tool)
        compare(load(HERE / "controls" / (label + ".json")), report)
        expected = "pass" if label == "reference" else "refused"
        if any(r["status"] != expected for r in report["rows"].values()):
            raise ValueError(label + " control failed")
        print(label, len(tasks), "matched", flush=True)
    for name in MODELS:
        folder = HERE / name
        answers = load(folder / "first.json")
        first = load(folder / "first-run.json")
        failed = failures(first)
        if failed != load(folder / "feedback.json"):
            raise ValueError("changed feedback")
        final = repair(answers, failed, load(folder / "patch.json"))
        for mode, submission in [("first", answers), ("retry", final)]:
            compare(load(folder / (mode + "-run.json")), score(tasks, submission, tool))
            print(name, mode, len(tasks), "matched", flush=True)
    for file, text in summarize().items():
        if (HERE / file).read_bytes() != text.encode():
            raise ValueError("changed " + file)
    print("900 outcomes and both result tables matched")


if __name__ == "__main__":
    recheck()
