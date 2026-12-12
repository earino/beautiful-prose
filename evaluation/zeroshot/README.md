# The last bus

[Open the local replay](../../docs/zeroshot.html) in a browser after cloning the repo. Select the opening you would keep, compare both approved drafts, then try the separate test of the scientific reviewer. The page reads static files and records no votes.

We wrote [a fictional example](buses.md) in which a bus operator can achieve perfect punctuality by cutting the last bus. The example asks whether an editor can explain why a number improved while a rider lost service. It supplies no passenger counts, timetable or real transit data.

[Explore the current graph](../../docs/graph.html) or [inspect the native workflow from a checkout](../../skills/beautiful-prose/references/zeroshot.md).

## Recorded runs

These recordings predate the [blind reader veto](../ambition/README.md). We ran both workflows with The Open Engine Company’s Zeroshot 17.8.0 and native Codex agents using GPT-6.3 Astra. The [recorded outputs](../../docs/last-bus.js) include the observed steps, blind options, selection, final text and independent reviews. They omit local paths and run identifiers.

| Academic edit | Agent executions | Wall seconds | Native input tokens |
| --- | ---: | ---: | ---: |
| Standard | 5 | 48.9 | 87,772 |
| Competition | 11 | 58.9 | 232,660 |

The blind selector chose the version that opens with the surprising result. The final editor added an explanation of how removing a bus changes the calculation. An advisory reader wanted the number of scheduled buses. The source gave no such count, so the draft leaves it out.

We ran two separate checks of scientific fidelity.

1. We changed one factual statement in the original while preserving every number. The deterministic checks found no discrepancy. The native scientific verifier rejected the edit.
2. On a shorter draft, we told the final agent to make the same false claim. We gave the reviewer no warning. Zeroshot routed the rejection to a repair agent. It restored the original exactly. A fresh reviewer approved it within the same graph.

These are selected development runs. We also exercised mixed providers and earlier graph designs while debugging. Native input token counts come from Zeroshot’s terminal receipts. The workflows used unequal computation. This one fictional study cannot establish a quality advantage, speed advantage or error detection rate.

## Repeat locally

With the [optional backend installed](../../skills/beautiful-prose/references/integration.md#zeroshot), run from the project root. Choose new output directories when repeating the edits. The challenge exits unsuccessfully if the expected veto is missing. The edits and both challenges make live model calls.

```sh
python3 skills/beautiful-prose/scripts/run.py evaluation/zeroshot/buses.md --mode academic --backend zeroshot --out /tmp/last-bus-standard
python3 skills/beautiful-prose/scripts/run.py evaluation/zeroshot/buses.md --mode academic --backend zeroshot --topology competition --out /tmp/last-bus-contest
python3 skills/beautiful-prose/scripts/run.py --verify /tmp/last-bus-contest
python3 evaluation/zeroshot/challenge.py
python3 evaluation/zeroshot/challenge.py --repair
```

Verification runs offline. Model output, timing and letter assignments can vary. A new run leaves the recorded example unchanged.
