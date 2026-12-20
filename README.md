# ProofBench

**Can a coding agent fix a proof after the verifier tells it what went wrong?**

ProofBench gives each model the same 100 missing proof expressions from [Rattle](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56). The theorem stays fixed. AnTT checks every answer, then the model gets one chance to repair each failure.

[Read the study](study/REPORT.md) · [Inspect the scores](study/leaderboard.md) · [Download the data](study/paired.csv) · [Evaluate your agent](study/README.md#evaluate-another-agent)

![Proofs accepted out of 100. GPT-6.3 Astra improved from 96 to 98, GPT-6.2 Sol from 90 to 99, and GPT-5.6 Luna from 26 to 35.](study/results.svg)

All three models missed the same four list membership proofs on their first attempt. After one retry, **every task had at least one accepted answer**. [Compare the four tasks](study/REPORT.md#four-shared-failures).

## When the proof is already there

On [List-285](study/astra/patch.json), the model tried several alternatives inside `first_of`. AnTT rejected the tactic call. Keeping only the first alternative produced a proof that checked.

```text
subst (λ r. Mem a r) (take-append-drop n l) ((mem-append_left (drop n l) m))
```

That proof says an item in a list's prefix belongs to the full list. We tried the same edit on every rejected answer with a single recognizable `first_of` call. **7 of 11 passed without another model call.** This follow-up experiment is separate from the scores above. [Inspect all 11 edits](study/diagnostic.json).

## Reproduce the results

You can replay the archived answers without a model account or API key. Start with Python 3.10+, Git, rustup, a native C toolchain and a POSIX shell. We tested on Apple Silicon macOS.

```sh
git clone https://github.com/archit15singh/proofbench.git
cd proofbench
rustup toolchain install 1.99.1 --profile minimal
./bootstrap.sh
python3 -m study.replay
python3 -m study.diagnose
```

The setup script fetches a pinned Rattle checkout into `../rattle` and builds AnTT locally. Set `RATTLE` to an absolute path to choose a different checkout location.

A successful replay prints `900 outcomes and both result tables matched`. That covers 100 reference proofs, 200 negative controls and 600 model verdicts across two rounds. The diagnostic command checks the 11 follow-up edits.

## What the scores measure

The benchmark tests individual AnTT proof expressions. Each task starts with earlier declarations restored, so one error cannot cascade through the file. The study covers natural numbers, integers, finite indices and lists. It does not establish that a model can maintain a whole Rattle repository.

Each model ran once. **164 of 212 accepted first answers matched the public upstream proof text exactly.** We cannot tell from the matches alone how the models arrived at those answers. See the [protocol](study/PROTOCOL.md) and [limitations](study/REPORT.md#methods-and-deviations) before comparing models.

## Work with ProofBench

- [Run your own model](study/README.md#evaluate-another-agent) on the frozen tasks and score its repairs.
- [Explore the original 35-task pilot](PILOT.md) for dependency changes, counterexamples and a local agent adapter.
- [Contribute a task](CONTRIBUTING.md) with a checked solution and a failing control.

Created by [Archit Singh](https://github.com/archit15singh) · [Apache 2.0](LICENSE) · [Source credits](NOTICE)
