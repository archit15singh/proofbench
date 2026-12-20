"""Check only a single expression within a trusted, fixed AnTT source."""

import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

from suite import PIN

ROOT = Path(__file__).resolve().parent
BINARY = Path(os.getenv("ANTT", ROOT / ".work/antt")).resolve()
TREE = Path(os.getenv("RATTLE", ROOT.parent / "rattle")).resolve()
FLAGS = ["check", "--no-cache", "--no-advice", "-j", "1", "src/Lib.antt"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def identity():
    def git(*args):
        return subprocess.check_output(["git", "-C", TREE, *args]).decode().strip()

    if git("rev-parse", "HEAD") != PIN or git("status", "--porcelain", "--", "antt"):
        raise ValueError(f"Require clean Rattle checkout at {PIN}")
    return {
        "rattle": PIN,
        "binary": sha(BINARY.read_bytes()),
        "flags": FLAGS,
        "extensions": ["nat"],
    }


def permitted(term):
    return (
        isinstance(term, str)
        and 0 < len(term) <= 512
        and term.strip()
        and re.fullmatch(r"[A-Za-z0-9_ (),.λ∙%/\x27{}=:ℕ≤<+*\-]+", term)
        and "--" not in term
        and not re.search(
            r"\b(?:axiom|axioms|postulate|where|unproved|from|use|pub|data|abbrev|steps)\b",
            term,
        )
    )


def check(template, term, timeout=20, validator=permitted):
    if not validator(term):
        return {"status": "invalid"}
    source = template.replace("HOLE", term)
    row = {"source": sha(source.encode())}
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        lib = TREE / "antt/lib"
        project = {
            "name": "bench",
            "mounts": {"std": str(lib), "native": str(lib / "native")},
            "native-extensions": ["nat"],
        }
        (root / "antt-project.json").write_text(json.dumps(project))
        (root / "src").mkdir()
        (root / "src/Lib.antt").write_text(source, encoding="utf8")
        start = time.monotonic()
        try:
            p = subprocess.run(
                [BINARY, *FLAGS],
                cwd=root,
                check=False,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=timeout,
            )
            if p.returncode == 0 and not re.search(
                rb"[1-9][0-9]* declaration\(s\) admitted, 0 rejected, 0 with holes",
                p.stdout,
            ):
                raise ValueError("missing AnTT success summary")
            row.update(
                code=p.returncode,
                status={0: "pass", 1: "refused", 3: "unknown"}.get(
                    p.returncode, "error"
                ),
                log=p.stdout.decode(errors="replace").replace(directory, "<work>")[
                    :1600
                ],
            )
        except subprocess.TimeoutExpired:
            row.update(status="timeout")
        row["ms"] = round((time.monotonic() - start) * 1000)
    return row
