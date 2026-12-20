# ProofBench

Can a coding agent repair a proof while the theorem stays fixed?

**Study 2** compares three models on [100 upstream proof tasks](study/README.md). Read the [findings](study/REPORT.md), [leaderboard](study/leaderboard.md) or [paired results](study/paired.csv). Run `python3 -m study.replay` after setup to verify all 900 study outcomes.

## Original pilot

ProofBench checks single-expression submissions with **AnTT**, the proof assistant shipped with [Rattle](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56). Every task has a checked reference answer and a rejected control. For repairs we also check the old proof against the old dependency.

**35 tasks · 80 control checks · Python standard library · Apache-2.0**

[Read the pilot](REPORT.md) · [Agent results](runs/leaderboard.md) · [Tactic baseline](baseline/leaderboard.md) · [Contribute](CONTRIBUTING.md)

## Try it

You need Python 3.10+, Git, rustup, Rust 1.99.1 and a native C toolchain. Tested on Apple Silicon macOS with Python 3.15. The scripts assume a POSIX shell. From this directory run

```sh
rustup toolchain install 1.99.1 --profile minimal
./bootstrap.sh
./verify.sh
```

Bootstrap fetches a pinned, shallow Rattle checkout in ../rattle if absent. Set RATTLE to an absolute checkout path to change it. Existing checkouts must already be at the pin with a clean antt directory. The script builds only the locked AnTT CLI, puts it under .work and removes its scratch build. ANTT can point to another trusted local build. Different builds can produce different binary hashes. Use pilot to rescore the included answers locally before using replay.

verify.sh runs the tests, reference and negative controls, agent rescoring, baseline and strict local replay. It then compares all 255 results to the archived evidence across builds, allowing different binary hashes, wall times and logs. For just the 80 controls, use `python3 bench.py audit`.

## Submit answers

```sh
python3 bench.py export .work/tasks.json
python3 bench.py score submissions/b-first.json .work/score.json
python3 bench.py replay .work/score.json
```

Export contains the current source, starter, category and previous version if applicable. Return one JSON object with exactly one key per task. Use null for skipped items. Each answer replaces HOLE with a single AnTT expression of at most 512 characters. See [the filter](judge.py) for the permitted alphabet. Task authors control imports, definitions, signatures, binding patterns, native extensions and project configuration. A candidate has no file-edit API. For example the answer for fill-size is `ap suc (law i v)`.

## Connect a local agent

```sh
python3 agent.py --retry .work/demo python3 "$PWD/baseline.py"
python3 bench.py replay .work/demo/round-1.json .work/demo/round-2.json
```

Supply a **new** output folder and a trusted executable with absolute script paths. The executable reads one JSON object on stdin with instruction and tasks, then prints the answer object on stdout. With --retry the second call receives only refused, invalid or skipped tasks, including the earlier answer and diagnostics. The runner retains accepted answers, rescoring the complete submission. Default adapter timeout is 300 seconds per batch. The example uses two deterministic tactics and needs no model account. Model choice, credentials and any inference charges belong to the adapter. Never put secrets in submissions or logs.

## Scoring and trust

Each pass earns one point out of 35. Null, invalid, refused, timeout and unknown receive zero and retain distinct labels. A checker invocation failure stops scoring. The judge uses a new directory for each task, no cache, no holes, a 20-second wall timeout, three parallel jobs and one checker thread per job. Acceptance requires exit 0 and a summary with zero holes and zero rejections. The native nat extension is trusted. Logs are capped at 1,600 characters. Replay checks the suite, binary digest, flags, pin, task set, generated source hashes, process codes and verdicts. Timing and diagnostic text may vary. Reports are local records without signatures.

AnTT checks mathematical propositions. The pilot does not compile .rt files, check MIR, verify executable behavior, or test arbitrary repository edits. A witness proves a contract permits an outcome. An implementation may never produce it. The small public tasks can be memorized. Run trusted adapters and submissions only. A temporary working directory does not restrict filesystem or network access. Use separate infrastructure for untrusted workloads.

## Files

- [suite.py](suite.py) defines the tasks and origin pin.
- [reference.json](reference.json) contains known solutions.
- [judge.py](judge.py) runs AnTT. [bench.py](bench.py) audits, scores and replays.
- [agent.py](agent.py) and [baseline.py](baseline.py) implement the adapter protocol.
- [NOTICE](NOTICE) lists adapted material. [LICENSE](LICENSE) covers this distribution.
