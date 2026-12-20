# Seven rejected expressions contained a proof that checked

**ProofBench study 2 · 20 December 2026**

We gave three coding models 100 missing proof expressions from Rattle's AnTT libraries. We let each model submit once, read the verifier's diagnostics and revise only its failures. GPT-6.3 Astra led on the first submission. GPT-6.2 Sol finished one task ahead after the retry. In a separate experiment, a simple change to how alternatives were presented to AnTT recovered seven rejected answers without asking a model to reason again.

## What the verifier accepted

Model | First pass | Fixed on retry | After retry | First passes identical to upstream
--- | ---: | ---: | ---: | ---:
GPT-6.3 Astra | 96/100 | 2 of 4 | 98/100 | 74 of 96
GPT-6.2 Sol | 90/100 | 9 of 10 | 99/100 | 70 of 90
GPT-5.6 Luna | 26/100 | 9 of 74 | 35/100 | 20 of 26

The one-task lead is fragile. This was one batch per model, with common context and related tasks. We cannot establish a general model ranking or isolate the effect of feedback from the extra attempt. Luna left 41 of 74 failed expressions unchanged. A retry budget tells us little about how many repairs an agent actually attempted.

[Generated leaderboard](leaderboard.md) · [Paired task records](paired.csv) · [Frozen study design](PROTOCOL.md) · [Reproduce the runs](README.md)

## A valid term inside an invalid tactic call

AnTT's `first_of` accepts a restricted list of tactic calls. A model can put a valid ordinary proof term into that list and lose the entire proof. Sol received nine `TacticRefused` diagnostics on its first attempt. Both of Astra's remaining failures after the retry had that diagnostic.

For example, the [prefix membership theorem](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/lib/native/src/List.antt#L285-L286) says that an item found in the first n elements belongs to the whole list. Astra's [revision](astra/patch.json) tried several alternatives in one call. The verifier rejected the wrapper. Taking just the first branch yielded this accepted proof.

```antt
subst (λ r. Mem a r) (take-append-drop n l) ((mem-append_left (drop n l) m))
```

The expression uses a membership proof for a prefix, appends the remaining elements, then rewrites the reconstructed sequence to the original list.

We tested this observation **after** scoring. For each refused submission with one recognized `first_of (...)`, take its first top-level argument in parentheses and leave all surrounding text fixed. This rule succeeded on 5 of 9 Sol first attempts and both Astra retries. The other four still failed. The scan uses a small parenthesis counter with no knowledge of the solution. It is an exploratory diagnostic for this syntax. The change was selected after reading the failures, and no leaderboard scores include it.

**Engineering implication.** Have the agent submit alternative proof terms separately. Let the verifier check each candidate with an explicit budget. Evaluate this on new tasks before claiming that the strategy generalizes. [Diagnostic code](diagnose.py) and [all eleven transformed expressions](diagnostic.json) make the observation testable.

## Four shared failures

Every first-pass success by Sol or Luna was also solved by Astra. The four tasks all three missed were consecutive [list membership lemmas](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/lib/native/src/List.antt#L273-L289). They were last in the List input, so position and mathematical topic are confounded.

Task | What had to be proved | Models that passed after repair
--- | --- | ---
List-273 | A valid indexed read returns a list member | Astra, Sol
List-278 | Membership supplies an in-bounds index with the desired value | Astra
List-285 | Prefix membership implies membership in the full list | Sol
List-288 | Suffix membership implies membership in the full list | Sol

Together, the final submissions cover every task. The best single submission covered 99. This describes a potential gain of one task for a system that checks each model's candidates. It does not include the cost of generating extra answers.

## Why a high score needs context

Of 212 accepted first-pass expressions, 164 matched the upstream answer character for character after flattening its lines. The other 48 differ as text. Even a changed binder name counts as a difference. The input files contain no literal full reference expression for the selected tasks, but related unmasked examples remain available. Public source may have appeared in training. Exact matches alone cannot tell us whether the model retrieved an answer or independently found a conventional proof.

The suite tests reconstruction of final proof clauses with earlier declarations restored. A failed answer never breaks the next problem. That isolates local proof work and makes repository maintenance a separate research question. We did not compile Rattle programs or test historical dependency updates. The original 35-task pilot remains separate.

## Methods and deviations

- We selected 40 natural-number, 16 integer, 14 finite-index and 30 native list declarations from one pinned upstream revision. Each original answer passed. Both reflexivity and a fixed five-tactic portfolio failed on every selected problem by design. This filter does not measure relative model performance against an independent baseline.
- Input hashes, source spans and the protocol were frozen before model runs. The [public snapshot](https://github.com/archit15singh/proofbench/commit/b1311bb5230935282a0f64a8b4114aecaef4ff83) preserves the original task definitions and protocol. Each model received the same four masked views and AnTT guide in a fresh Codex context at medium reasoning effort. Models used local file operations. Input isolation was by instruction. Model labels are the requested host selectors. There is no independent serving attestation or matched token budget.
- During submission collection the supervisor prematurely scored a 56-answer Sol draft. Its temporary feedback was removed before the authorized retry. Sol reported that it read no early diagnostics. One of those 56 expressions changed before submission, Nat-239, which failed both times. All 56 verdicts were unchanged. Only the complete 100-answer submission is in the results. A separate output directory for future grading would eliminate this ambiguity.
- Feedback was limited to the first 1,600 characters of checker output per failure. All 300 initial answers and all 88 requested repair entries were supplied. The reported scores count only accepted expressions. No run in the scored batches timed out or required an infrastructure exception.
- There were three independent model conversations, all from the same provider. The experiment omits cross-provider comparisons, repeated sampling, inference cost, private test data and generalization to unseen APIs.
