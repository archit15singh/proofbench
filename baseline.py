"""Deterministic tactic baseline. No model or reference solutions."""

import json
import sys

tasks = json.load(sys.stdin)["tasks"]
print(
    json.dumps(
        {k: "grind" if "feedback" in task else "omega" for k, task in tasks.items()}
    )
)
