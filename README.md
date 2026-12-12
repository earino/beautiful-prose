# Beautiful Prose

Beautiful Prose is an editorial skill for Codex and Claude Code. It edits academic papers, essays, and technical reports. After the last edit, a separate reviewer compares the revision with the original and can veto a change that alters a claim.

[Visit the project page](https://earino.github.io/beautiful-prose/) · [Read the evaluation](evaluation/RESULTS.md) · [See the actual diff](evaluation/results/md-v3/changes.diff)

## How does a library branch go from first to seventh with the same readers and the same loans?

In our fictional library study, a reader could ask to collect a book later without leaving the waiting list. We called that a deferral. One clock counted every day from request to collection. The other paused during the deferral. Alder ranked first when the comparison included deferrals and seventh when it excluded them.

**Original paragraph**

> We imported the records in branch order, converted timestamps to local time and produced one table for each clock. We checked each table against the branch register. The rank comparison then showed that Alder moved from first to seventh when we excluded deferrals, although its readers and loans were the same in both tables.

**Edited paragraph**

> Alder ranked first when we included deferrals and seventh when we excluded them. Its readers and loans were the same in both tables.

The draft’s results paragraph began with how we imported records and converted timestamps. Only at the end did it report Alder’s change in rank. The editor moved the processing details into “Measuring a wait.” In “The second clock,” it introduced deferrals before explaining why the clocks gave different answers. It gave Alder’s change in rank a paragraph of its own.

The revision also made clear why rank alone couldn’t tell us how many days the two measures differed by. Across the participating branches, the study could not establish whether the difference between the clocks was practically important. It did not assess which ranking was fairer to readers.

[Original paper](evaluation/fixtures/markdown/paper.md) · [Edited paper](evaluation/results/md-v3/manuscript/paper.md)

## Install

Use Python 3.10+ on macOS or Linux with an authenticated Codex CLI or Claude Code CLI. Keep the clone in a stable location.

```sh
git clone https://github.com/earino/beautiful-prose.git
cd beautiful-prose
python3 packaging/install.py --rebuild .
python3 packaging/install.py
```

The first command after cloning fetches five pinned skills and verifies their hashes. The second registers all six skills for your account. Open a new client session. In Codex, enter `$beautiful-prose --mode academic main.tex`. In Claude Code, enter `/beautiful-prose --mode essay article.md`.

## What the tests found

In one test, the original draft said the authors used an equation. The edited sentence explained what the equation computes. The equation was intact, and the sentence was easier to read. But the sentence no longer said the authors had used the equation. Both style judges preferred the edited draft. The first fidelity reviewer approved it too. We kept the failed example, revised the review instructions, and repeated the test against the original. The follow-up review caught the omission.

The suite uses fictional manuscripts. Its two blinded model judges assessed twelve criteria across two manuscripts. One judge preferred the edits on ten criteria, the other on nine. Each judge rated the remaining comparisons as ties. These judgments tell us how those models read those examples. Human readers have yet to evaluate them.

[Inspect the original](evaluation/fixtures/latex/sections/measure.tex) · [Rejected candidate](evaluation/results/tex-v5/manuscript/sections/measure.tex) · [Follow-up veto](evaluation/results/tex-v5-followup-review.json) · [Corrected paper](evaluation/results/tex-final/compiled.pdf)

## Use it in a paper pipeline

The default run preserves the original and writes a separate candidate, diff, and reports. The independent reviewer sees the original, final revision, full diff, and available evidence. Any unresolved veto or unavailable reviewer blocks approval. Check both exit codes before advancing. TeX projects also need a supported TeX engine and build sandbox.

```sh
runner="$HOME/.agents/skills/beautiful-prose/scripts/run.py"
python3 "$runner" main.tex --mode academic --non-interactive --out editorial-run &&
python3 "$runner" --verify editorial-run
```

The chosen model service receives the manuscript and supporting material. Authors remain responsible for scientific correctness and any disclosure their venue requires. Codex and Claude participated in development and evaluation. The evaluation uses synthetic texts.

[Modes, limits, reports, and recovery](skills/beautiful-prose/references/integration.md) · [Editorial procedure](skills/beautiful-prose/references/editorial.md) · [Reproduce the trials](evaluation/README.md) · [Install and update](packaging/INSTALL.md)

## Credits and license

| Editorial technique | Upstream project |
| --- | --- |
| Conceptual sequencing and argument structure | Matt Pocock’s [Writing Beats and Writing Shape](https://github.com/mattpocock/skills) |
| Paragraph cohesion and sentence revision | Agenta’s [Style Editing](https://github.com/Agenta-AI/agenta) |
| Clarity and concision | Jesse Vincent’s [Writing Clearly and Concisely](https://github.com/obra/the-elements-of-style), with William Strunk Jr.’s early text |
| Voice and stock phrasing | Siqi Chen’s [Humanizer](https://github.com/blader/humanizer) |

The original implementation, documentation, and synthetic evaluation materials use the [MIT license](LICENSE). Upstream resources retain their own licenses and attribution. [Pinned sources and modifications](upstream-lock.json). The landing page uses [Instrument Serif under the SIL Open Font License](docs/assets/Instrument-Serif-LICENSE.txt).
