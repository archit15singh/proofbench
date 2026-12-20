# ProofBench · 100 upstream AnTT tasks

[Research report](REPORT.md) · [Leaderboard](leaderboard.md) · [Task-level CSV](paired.csv) · [Protocol](PROTOCOL.md)

Run commands from the repository root. See the [setup instructions](../README.md) for Rust, Python and the pinned Rattle checkout. No model credentials are needed to replay saved answers.

## Verify

```sh
./bootstrap.sh
python3 -m unittest discover -s tests
python3 -m study.replay
python3 -m study.diagnose
```

Replay reruns 100 references, 100 reflexivity controls, 100 fixed tactic controls, and 600 model verdicts. It compares the suite and answer digests, source hashes, pinned revision, switches, extension set, return codes and outcome labels. It regenerates the two result tables in memory. A verifier rebuilt locally can have a different executable hash. Timings, paths and diagnostic text may also differ. The diagnostic command independently checks the 11 exploratory cases. The pilot uses [verify.sh](../verify.sh).

## Evaluate another agent

```sh
python3 -m study.run export .work/candidate
# Give the participant only the exported directory and PROMPT.md.
# After the participant finishes writing first.json, run
python3 -m study.run first .work/candidate
# Give the same participant RETRY.md and feedback.json.
# Once patch.json is complete, run
python3 -m study.run retry .work/candidate
```

Use a fresh directory per run. Review the files before allowing a participant to read them. Give each participant the same inference settings and record the model selector separately. The pilot's automatic adapter has a different task schema. The study uses a file-based exchange and makes no provider calls. Only run trusted local workloads. The directory boundary is not a sandbox.

First answers map task IDs to expressions. A missing or null response counts as a skip. Extra IDs and duplicate keys are errors. The patch must include exactly the failed IDs. Accepted expressions carry over unchanged. The final run rechecks all 100. Results are in first-run.json and retry-run.json. For independent controls run `python3 -m study.run audit .work/new-controls` with a fresh path.

## Trace a task

[freeze.json](freeze.json) binds each ID to its declaration, upstream file, replacement lines, template digest and flattened answer digest. The suffix is the declaration line. Start and end identify the proof clause. [extract.py](extract.py) derives each problem from [Rattle](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/lib). The exported views mask all selected answers and remove full-line comments. Each check restores the original prefix only through the selected clause. Nat omits three child module declarations. The generated project has a single file with the native nat extension enabled. See [judge.py](../judge.py) for verifier invocation.

The original runs are in [astra](astra/), [sol](sol/) and [luna](luna/). Each contains initial terms, archived verdicts, feedback, edits and revised verdicts. The verifier accepts alternative expressions. Proof text similarity contributes no points. [analysis.py](analysis.py) generates the Markdown and CSV files. Columns ending in exact indicate a literal match on an accepted first expression. Columns ending in changed indicate a different term on retry. No evaluation uses the pilot's answer file.
