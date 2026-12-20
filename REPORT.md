# One verifier message fixed one proof

ProofBench pilot · 20 December 2026 · Apple Silicon macOS

Two independent Codex sessions solved every task in the first batch. A deterministic arithmetic tactic also solved **all ten repairs**. The most revealing result appeared when we added five proofs adapted from the Rattle chunks example. One session missed all five using the same invalid tactic pattern. The other session missed one, then repaired it after seeing a verifier diagnostic.

## Results

Run | Completion | Repair | Witness | Chunks | Total
--- | ---: | ---: | ---: | ---: | ---:
[omega](baseline/round-1.json) | 0 | 10 | 0 | 0 | 10/35
[omega then grind on failures](baseline/round-2.json) | 0 | 10 | 9 | 1 | 20/35
[A, one submission](runs/a-blind.json) | 10 | 10 | 10 | 0 | 30/35
[B, first submission](runs/b-first.json) | 10 | 10 | 10 | 4 | 34/35
[B, after one retry](runs/b-revised.json) | 10 | 10 | 10 | 5 | 35/35

The only paired feedback comparison is B before and after. A and B used separate sessions of the same underlying Codex model. Differences between the first attempts cannot be attributed to feedback. These are single observations. No cross-model ranking, statistical effect, cost or model latency was measured.

## What changed

In front, the agent must prove that taking the first h chunks leaves an earlier chunk unchanged. B wrapped a rewrite with an explicit continuation inside first_of. AnTT refused that tactic form. B removed the wrapper and kept the successful rewrite.

```antt
rw (drop-take, take-take) (ap (λ n. take n (drop (p * s) xs)) omega)
```

Only front changed between [B's initial](submissions/b-first.json) and [revised](submissions/b-revised.json) answers. The checker's refusal identifies a tactic usage error. It does not establish that the intended mathematics is false.

## Method and provenance

We used two fresh Codex subagents without inherited chat history. They received the same first 30 tasks in one JSON batch, access to the upstream AnTT skill and instructions to write expressions only, without looking up answers or running the checker. A had one attempt. B could revise once after diagnostic feedback. The supervisor relayed feedback manually. The agent CLI separately ran the deterministic baseline. Agent access restrictions were by instruction. Archived answers can be regraded exactly, while generation may vary.

After seeing B solve the initial batch, we added a second batch of five tasks for both sessions. The extra tasks are exploratory. They were selected after observing the initial ceiling. The revised run preserves all 34 accepted expressions. The 35 tasks comprise

- **10 completion** tasks with missing induction steps, adapted from [native list lemmas](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/lib/native/src/List.antt). We specialize the sequence and provide the base cases.
- **10 repair** tasks with synthetic changes to a transparent arithmetic helper. The theorem and binder names stay fixed. The old proofs all pass [before](runs/previous.json) and fail [after](runs/starter.json).
- **10 witness** tasks requiring a constructive input and output, proofs of admissibility under the new contract and a contradiction under the old one. These are synthetic weakened or changed contracts.
- **5 chunks** tasks adapted from [Halves.antt](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/chunks/proofs/Halves.antt). These reuse actual native library lemmas. We specialize the item type, extract the chunk definition, and give front a derived fit condition.

The [reference run](runs/reference.json) passed 35/35. The [starter run](runs/starter.json) received 35 checker refusals. Each task is checked separately. Tasks share structures and libraries, so the observations are correlated.

## What deserves a larger study

The arithmetic repairs are calibration cases. Count performance beyond a fixed tactic baseline separately. Next collect held-out changes from actual dependency histories, include opaque definitions and changed lemma interfaces, freeze the tasks before evaluation, and randomize feedback access across repeated runs of multiple models. Record inference cost and distinguish elaboration errors from remaining mathematical obligations. The current data support a small proof-expression benchmark. They leave repository-scale maintenance ability open.
