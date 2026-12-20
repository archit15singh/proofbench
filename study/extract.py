"""Derive tasks from exact upstream source spans. Never expose solutions in the export."""

import re

from judge import TREE

SELECT = {
    "Nat": [
        88,
        93,
        102,
        110,
        122,
        127,
        135,
        140,
        145,
        148,
        152,
        183,
        231,
        235,
        239,
        259,
        341,
        364,
        367,
        389,
        395,
        399,
        408,
        416,
        442,
        451,
        460,
        464,
        468,
        472,
        478,
        493,
        503,
        506,
        511,
        514,
        534,
        539,
        570,
        574,
    ],
    "Int": [78, 85, 93, 99, 106, 113, 130, 180, 189, 192, 226, 231, 236, 266, 272, 280],
    "Fin": [55, 64, 167, 211, 265, 275, 281, 289, 297, 303, 343, 349, 368, 406],
    "List": [
        65,
        69,
        74,
        77,
        92,
        99,
        117,
        123,
        134,
        141,
        146,
        152,
        159,
        167,
        174,
        180,
        194,
        200,
        219,
        225,
        230,
        236,
        245,
        252,
        259,
        265,
        273,
        278,
        285,
        288,
    ],
}
BASE = "first_of (omega, grind, search, cc, assumption)"


def build():
    cases, views = {}, {}
    for name, indices in SELECT.items():
        rel = (
            "antt/lib/"
            + ("native/" if name == "List" else "")
            + "src/"
            + name
            + ".antt"
        )
        lines = (TREE / rel).read_text(encoding="utf8").splitlines()
        if name == "Nat":
            lines = [
                "" if re.match(r"^pub mod (Compare|Fin|Identity)$", s) else s
                for s in lines
            ]
        masked = lines.copy()
        for number in indices:
            i = number - 1
            indent, law = re.match(
                r"^( *)(?:(?:unfoldable|abbrev|pub) )*([^ ]+) ", lines[i]
            ).groups()
            j = i + 1
            while (
                j < len(lines)
                and lines[j].strip()
                and lines[j].startswith(
                    (indent + " ", indent + law + " ", indent + "unfolding ")
                )
            ):
                j += 1
            k = max(
                x
                for x in range(i + 1, j)
                if lines[x].startswith(indent + law + " ")
                and re.search(" =($| )", lines[x])
            )
            tail = " ".join(x.strip() for x in lines[k:j])
            lhs, sep, rhs = re.split(r"( = )(?=[^}]*?(?:\{|$))", tail, maxsplit=1)
            if not sep or not rhs or "--" in rhs:
                raise ValueError(law)
            lhs = indent + lhs
            key = f"{name}-{number}"
            source = "\n".join(lines[:k] + [lhs + " = HOLE"]) + "\n"
            cases[key] = {
                "module": name,
                "law": law,
                "path": rel,
                "start": k + 1,
                "end": j,
                "source": source,
                "reference": rhs,
            }
            masked[k:j] = [lhs + " = HOLE_" + key] + [""] * (j - k - 1)
        views[name] = (
            "\n".join(
                s for s in masked[:j] if s.strip() and not s.lstrip().startswith("--")
            )
            + "\n"
        )
    if len(cases) != 100 or len({t["reference"] for t in cases.values()}) != 100:
        raise ValueError("expected 100 unique tasks and answers")
    return cases, views


def inputs():
    tasks, views = build()
    content = {name + ".txt": view for name, view in views.items()}
    content["guide.md"] = (TREE / "skills/antt/SKILL.md").read_text()
    return tasks, content


def manifest():
    from judge import ROOT, sha
    from suite import PIN

    tasks, files = inputs()
    for file in ("PROTOCOL.md", "PROMPT.md", "RETRY.md"):
        files[file] = (ROOT / "study" / file).read_text()
    rows = {}
    for k, t in tasks.items():
        if any(t["reference"] in view for view in files.values()):
            raise ValueError(f"literal solution exposed: {k}")
        rows[k] = {
            **{f: t[f] for f in ("path", "law", "start", "end")},
            "template": sha(t["source"].encode()),
            "answer": sha(t["reference"].encode()),
        }
    return {
        "pin": PIN,
        "files": {k: sha(v.encode()) for k, v in files.items()},
        "tasks": rows,
    }
