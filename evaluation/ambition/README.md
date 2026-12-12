# How far would you edit?

We suspected the selector might favor familiar wording even when it had better choices. We tried four ambition settings on three short fictional texts. Then we gave two models the same versions twice, reversing the order on the second reading.

**[Try the blind comparison](../../docs/ambition.html)** in a local browser. You can compare complete drafts or the anonymous proposals from a single paragraph contest. Only the complete drafts went through the final review process.

## What won

All twelve assembled drafts passed scientific, technical, voice and reader checks. The independent reader preferred the candidate in eight runs and called four ties. The reader never vetoed a naturally generated edit in this sample. We tested the veto separately below.

The table reports the forced choices in the follow-up. Each cell gives the first reading and the reading in reverse order. A shared entry means two editors produced exactly the same text.

| Text | Complete drafts, Codex | Complete drafts, Claude | Paragraphs, Codex | Paragraphs, Claude |
| --- | --- | --- | --- | --- |
| The last bus | Bold / Bold | Bold / Bold | Expressive / Expressive | Expressive / Expressive |
| The return slip | Radical / Balanced | Radical / Radical | Shared / Shared | Narrative / Shared |
| Two ways to leave | Radical / Radical | Bold / Balanced | Radical / Radical | Radical / Radical |

The shared essay entry came from the expressive and explanatory editors. We found no consistent preference for the conservative editor in these three contests. An editor’s label is a poor proxy for how much changed. The essay illustrates why.

Across the three pieces, Zeroshot reported 669,201 input tokens for restrained editing, 677,152 for balanced, 782,989 for bold and 850,239 for radical. The radical runs used about 26% more input tokens than balanced. These totals exclude follow-up judging and the planted challenges.

A level describes the options the system explored. An editor label identifies one proposal. The radical setting can choose the conservative editor, keep the original or revise a selection in the final pass. An independent reader can then object to the complete draft.

### The last bus

In [the simulation](../zeroshot/buses.md), cutting the last bus raised the on-time rate to 100%. Every bus still on the schedule arrived at the same time as before. Some people lost their ride home.

Both models picked the bold draft in both orders. The radical draft used the same opening paragraph. The differences were in the closing sentence. The bold version went straight to the people who lost their ride. The radical version reminded us again that this was a simulation. [Inspect the drafts and votes](records/buses.json).

### The return slip

[The essay](../fixtures/essay/essay.md) already had a memorable ending. The four final readers each called their comparison with the original a tie. When forced to pick from the full set, the judges chose the radical run three times. Its approved edit dropped two instances of “that” and changed “next to” to “beside.”

The radical editor itself proposed “I remember the blue.” The original tells us that the shelf was blue. It never tells us that the color was what the author remembered. The selector chose another version. That sentence never reached the final reviewers, so we cannot credit them with catching it. [Inspect the rejected alternative](records/essay.json).

### Two ways to leave

[The technical note](../fixtures/expansion/measure.md) read like a reminder to someone who already knew the calculation. The radical run chose the editor working from the brief. The approved draft names both ways a request can close and tells the reader exactly what to divide. [Inspect the alternatives](records/manual.json).

## Can the reader actually stop an edit?

We first made a sentence about counting visitors needlessly bureaucratic. The scientific reviewer found it faithful. The voice reviewer and the reader both objected. The repair restored the original. This [first test](records/voice-and-quality.json) failed to isolate the reader’s effect.

For the [second test](records/quality.json), we kept every sentence intact and moved the definition of “shelf interval” after the example that used it. The scientific and voice reviewers accepted the change. The blind reader preferred the original and vetoed the edit. The graph routed the objection to the repair agent. It restored the definition to the opening. A fresh review passed. These were deliberately planted defects, separate from the editing study.

## Method and limits

- Each level ran once per text with native Zeroshot 17.8.0 and GPT-6.3 Astra. We used academic mode for the simulation, essay mode for the memoir and full mode for the technical note. The presets use different prompts, candidate counts and amounts of computation.
- Within each run, the selector saw randomized alternatives and local context. A separate reader compared the complete draft with the original in random order. That reader could call a tie. A clear preference for the original triggered repair. We checked the approved files with the driver’s hash verification.
- In the follow-up, fresh Codex and Claude Code sessions used GPT-6.3 Astra and Claude Opus 5.5. We compared the original with approved drafts, then compared the radical contest’s proposals using the selector rubric and context reconstructed from the source. We combined byte-identical options. The comparison script used a seeded shuffle, then reversed that order. Each judge had to pick one version. A split vote can reflect sampling variation or order. The order tests do not isolate the cause.
- The records include the options, assignments, reasons, review rounds and token usage for the editing graphs. Local paths and session identifiers are excluded. Alternatives outside the approved draft may contain errors. The model judgments are subjective. The software checks verify bytes, protected content and decision records. They cannot establish scientific truth or human enjoyment.
- Three texts and two models offer little evidence about other genres or longer manuscripts. No people voted in this study. The follow-up judges saw the same material twice in fresh sessions. Treat those readings as paired observations. A preference for an editor label does not measure the size of the change.

## Reproduce

From the checkout, verify the recorded data without model calls.

```sh
python3 evaluation/ambition/replay.py
```

For a new study, install the [native backend](../../skills/beautiful-prose/references/integration.md#zeroshot) and authenticate both CLIs. These commands use live providers and may consume substantial quota. Use a fresh private output directory. The experiment keeps existing attempts, including holds. The comparison caches votes for the same prompts and text. New runs can produce different answers.

```sh
out="$(mktemp -d)"
python3 evaluation/ambition/experiment.py "$out" --jobs 3
for study in buses essay manual; do
  python3 evaluation/ambition/compare.py "$out" "$study" --jobs 3
done
python3 evaluation/ambition/challenge.py > "$out/quality.json"
```

The challenge reproduces the second test. The first is retained as a development record. The website reads a compact static copy of the checked-in records. Regenerate it with `python3 evaluation/ambition/replay.py --write` after reviewing any changes.
