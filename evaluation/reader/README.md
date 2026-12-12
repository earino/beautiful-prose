# How often does the reader say no?

We gave the native competition reader ten fictional passages in light mode. Each had two alternatives. We intended one to make the prose worse and the other to be an acceptable edit. These are author labels. A reader can reasonably disagree.

**[Explore the pairs and votes](../../docs/graph.html#evidence)** · [Source texts](cases.json) · [Every ballot and observation](ballots.json) · [Mixed repair](mixed.json)

## Results

| Measure | First presentation | Four presentations |
| --- | ---: | ---: |
| Veto on planted defects | 8/10 | 29/40 (72.5%) |
| Veto on clean controls | 0/10 | 0/40 (0%) |

Six planted defects drew a veto on every presentation. Three drew votes on both sides of the veto threshold. The glass tray passage drew no vetoes. All four sessions preferred ending on the result, even though we expected a detail about the tray material to interrupt the explanation. Zero false vetoes here cannot establish a zero false-veto rate elsewhere.

We defined a veto as a preference for the original. A tie and a preference for the edit both let it proceed. Across 20 pairs, five changed their three-way result at least once. Three changed the binary veto decision. With four votes per pair there are six unordered comparisons between votes. We counted disagreements over all six, including nonadjacent votes.

| Decision changed | Same placement | Reversed placement | All |
| --- | ---: | ---: | ---: |
| Veto or proceed | 1/40 | 10/80 | 11/120 |
| Original, tie or edit | 4/40 | 16/80 | 20/120 |

On the choppy instructions, the model chose LEFT four times, praising the repeated wording on one side and criticizing it on the other. The alternation also changes the time of presentation. We cannot assign the difference to placement alone.

The effective variety is ten source passages. Ballots reuse pairs, and the disagreement counts reuse ballots. The sample includes a conspicuous grammatical error, arguable preferences, and ambiguity that could also affect meaning. These are descriptive checks of one configured reader. We have no estimate for unseen real papers or human preferences. The benchmark measures the reader in isolation. It says nothing about whether other gates would also veto these drafts.

## Procedure

We wrote [the fixtures](cases.json) before starting the batch and used every result. The first turn alternates the side of the edit by passage and reverses it for the control. Every later turn swaps sides. Each pair has two presentations per side. The turn is a schedule index, independent of concurrent completion order.

[measure.py](measure.py) extracts the production reader node and its native binding from the graph compiler at commit 577fe46. Each presentation ran in its own local Zeroshot 17.8.0 graph with GPT-6.3 Astra via Codex. The model received two texts under the same filename and the mode. It never received our labels or previous votes. The native quality function mapped LEFT, RIGHT or TIE back to the edit or original after each reply. In the records, slot is the candidate side and turn starts at zero.

## Can a good edit survive a veto?

[Watch the recorded run](../../docs/replay.html) · [Timing and playback details](player/README.md)

[mixed.py](mixed.py) runs a separate live light-mode competition graph. It asks the director for an empty focus to skip the paragraph contest and replaces the final editing instruction with a fixed mixed draft. Both reviews, the repair and all decisions use the production graph. The script checks the candidate hash before interpreting the first vote.

The first reader preferred the original and objected to the late definition. The other gates passed. The repair restored the original order while keeping “We used the loan records to calculate the median.” The second reader preferred the repaired draft. Both diffs against the original were nonempty. This single graph probe does not estimate a repair success rate. It does not go through the outer publication driver.

## Reproduce

From the checkout, replay the saved decisions and verify the displayed matrix, both candidate hashes and both diff hashes offline.

```sh
python3 evaluation/reader/replay.py
```

A fresh run needs the [native installation](../../packaging/INSTALL.md), pinned skills and provider access. These commands start **80 paid reader sessions** plus the separate mixed graph. Use a fresh directory for each study. Reuse that directory only to resume an interrupted batch with unchanged fixtures and settings. Existing ballots are skipped. The new ratings and repair can vary.

```sh
work=$(mktemp -d)
python3 evaluation/reader/measure.py "$work/votes"
python3 evaluation/reader/replay.py --collect "$work/votes"
python3 evaluation/reader/mixed.py > "$work/mixed.json"
```

The collection command summarizes new votes and checks the archived mixed repair. Inspect the new mixed record separately. Neither command replaces the archive.
