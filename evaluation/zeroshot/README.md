# The last bus

[Open the local replay](../../docs/zeroshot.html) in a browser after cloning the repo. Select the opening you would keep, compare both approved drafts, then try the separate test of the scientific reviewer. The page reads static files and records no votes.

We wrote [a fictional example](buses.md) in which a bus operator can achieve perfect punctuality by cutting the last bus. The example asks whether an editor can explain why a number improved while a rider lost service. It supplies no passenger counts, timetable or real transit data.

## Recorded runs

All three edits used Codex with the CLI default model and The Open Engine Company’s Zeroshot 17.8.0. Codex did not report a model ID. The [recorded outputs](../../docs/last-bus.js) include the blind options, selection, final text and independent reviews. They omit local paths and run identifiers.

| Academic edit | Calls | Wall seconds | Input tokens including cache reads |
| --- | ---: | ---: | ---: |
| Standard | 5 | 57.6 | 102,966 |
| First competition | 11 | 63.1 | 267,241 |
| Second competition | 11 | 61.5 | 267,415 |

In the first competition, three editors produced very similar openings. We revised their instructions before the second run. One editor now leads with the finding. Another explains the mechanism step by step. The third aims for a minimal edit. The first run and the standard run used earlier development builds. Timing includes concurrent work and variable service latency. These runs cannot establish a speed or quality advantage.

The second selector preferred the explanation of the denominator. The final editor changed that explanation. The scientific reviewer found it faithful. The advisory reader found it repetitive. A reader who prefers the shorter standard edit has a good reason to keep it.

We then changed one factual statement in the original while preserving every number. The deterministic checks found no discrepancy. A fresh Codex reviewer rejected the edit because it reversed the result. This separate challenge tests detection on one example. It does not estimate a detection rate.

## Repeat locally

With the [optional backend installed](../../skills/beautiful-prose/references/integration.md#zeroshot), run from the project root. Each command uses a new output directory or prints a verdict. The challenge exits unsuccessfully if the expected veto is missing. The two edits and the challenge make live model calls.

```sh
python3 skills/beautiful-prose/scripts/run.py evaluation/zeroshot/buses.md --mode academic --backend zeroshot --out /tmp/last-bus-standard
python3 skills/beautiful-prose/scripts/run.py evaluation/zeroshot/buses.md --mode academic --backend zeroshot --topology competition --out /tmp/last-bus-contest
python3 skills/beautiful-prose/scripts/run.py --verify /tmp/last-bus-contest
python3 evaluation/zeroshot/challenge.py
```

Verification runs offline. Model output, timing and letter assignments can vary. A new run leaves the recorded example unchanged.
