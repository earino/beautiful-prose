# Beautiful Prose

I use LLMs to write a lot these days.

If I put my name on something and get a fact wrong, that’s on me. I think the same goes for boring you to death halfway through the second paragraph.

I built Beautiful Prose because I want the things I write to be a joy to read. I wanted an editor that would notice the good bit I buried on page four and ask what you’d need to know for it to make sense on page one.

Beautiful Prose is an open-source editing skill for Codex and Claude Code. It reads the whole draft to work out who you’re writing for and what you hope will stay with them. Then it works through the order of the ideas, the connections between paragraphs and the sound of the sentences.

A second AI reader compares the revision with the original. It can veto an edit that changes what you meant. You get both drafts and a record of what changed. You decide which one deserves your name.

[**Which version would you publish?** Try the blind comparison](https://earino.github.io/beautiful-prose/) · [Methods and licensed sources](evaluation/published/README.md)

Can a cat tell where you are from your voice? Takagi and colleagues played each cat a recording of its owner calling its name five times through a speaker outside the room. A moment later, the cat heard either its owner’s voice or a stranger’s. Either voice could come from the same speaker or a second one inside the room.

Try explaining that experiment in a few sentences. You need to keep track of two speakers, two voices, and four ways to combine them. The reader needs to know that the cats showed the most surprise when their owner’s voice came from the second speaker. The authors also took care to distinguish what the cats did from what they might have been thinking.

We used GPT-6.3 Astra for both the single-prompt edit and the selected Beautiful Prose rerun. You can use Beautiful Prose with other models. [Both first attempts are documented](evaluation/published/README.md#selection-and-first-attempts). You can compare both edits with the published text before you see the labels. We included a second paper about pigeons learning to classify medical images. Both papers are available under CC BY 4.0.

## Would you keep the original?

A bus operator cuts the last bus of the night. On-time arrivals rise from 90% to 100%. Some people can no longer get home. Which part would you tell the reader first?

[Try the local Zeroshot demo](evaluation/zeroshot/README.md). Three editors try the same paragraph. A fourth reader picks from four anonymous versions, including the original. You can compare the approved drafts and see what happened when we changed one fact without touching a number.

[The optional native Zeroshot backend](skills/beautiful-prose/references/integration.md#zeroshot) runs the editors and reviewers in one graph. You can give Claude the expressive edit and Codex the scientific review. A veto routes the draft to a repair agent. A fresh reviewer compares the result with the original. Zeroshot can retain manuscript text in local history. The default Python backend still works independently.

## Can you show me what changed?

After an edit, ask **“Can you show me the changes you made?”** Beautiful Prose opens the comparison in your browser. In **Adaptive** view, small edits appear in the sentence. Larger rewrites appear side by side.

![Adaptive view of the Zeroshot article. Edits 1 and 3 appear inline, with deletions struck through in red and additions underlined in green. Edit 2 shows the original and revised paragraphs side by side.](docs/assets/adaptive-view.png)

*In edit 2, the new opening sentence explains why the reader preferred the right draft. The rest of the paragraph stays in view so you can judge whether the explanation helps.*

Press **J** or **K** to move between changes. Click a number in the margin to read the notes for that passage. The viewer works offline and makes no model calls.

[Open a saved run](skills/beautiful-prose/references/integration.md#show-previous-changes) · [Changelog](CHANGELOG.md)

## How much should the editor try?

Set [editorial ambition](skills/beautiful-prose/references/integration.md#editorial-ambition) separately from genre. A methods section might need only a light touch. The opening of the same paper might be worth writing from scratch. Both deserve the same scrutiny.

Try `--ambition radical` with native Zeroshot competition. One editor receives a factual brief without the original paragraph. It has to work out how to explain the idea for itself. Its version competes with four other edits and the original. The default remains `balanced`.

In native competition, a separate reader compares the complete drafts in random order. If the reader clearly prefers the original, the edit goes back for repair. A tie leaves the other reviewers to decide. [See the blind tests and the limits of the evidence](evaluation/ambition/README.md).

## How does a reader stop an edit?

[Watch a real run in 3D](https://earino.github.io/beautiful-prose/replay.html) · [Local replay](docs/replay.html)

Follow one paragraph through two rounds of review. Pause at the veto and compare the draft with the original. The timestamps and all four drafts come from [the recorded mixed edit](evaluation/reader/player/README.md).

[Explore the native Zeroshot graph](https://earino.github.io/beautiful-prose/graph.html) or open [the local page](docs/graph.html) in a browser. Switch between workflows, inspect what each reviewer sees and follow a real veto on a deliberately awkward paragraph.

On ten fictional passages the reader vetoed [29 of 40 planted edits and none of 40 controls](evaluation/reader/README.md). Three pairs got a veto on some readings and passed on others. Each pair appeared four times.

Python runs the default workflow. [The Zeroshot guide](skills/beautiful-prose/references/zeroshot.md) explains when to use the second backend, how to inspect a graph without model calls and what to do when a review fails.

## Install

Use Python 3.10+ on macOS or Linux and sign in to either Claude Code or Codex. **Claude Code alone can handle both editing and review.** You can use it without installing Codex or creating an OpenAI account. Keep the clone in a stable location.

```sh
git clone https://github.com/earino/beautiful-prose.git
cd beautiful-prose
python3 packaging/install.py --rebuild .
python3 packaging/install.py
```

The first command after cloning fetches five pinned skills and verifies their hashes. The second registers all six skills for your account. Open a new session in your chosen client.

| Client | Edit a paper |
| --- | --- |
| Claude Code | `/beautiful-prose --mode academic main.tex` |
| Codex | `$beautiful-prose --mode academic main.tex` |

By default, the reviewer uses the same CLI as the editor in a fresh session. The CLI chooses its default model unless you specify one. If you run the Python driver directly, it defaults to Codex. Add `--engine claude` to use Claude Code for both steps.

## When should an editor leave a sentence alone?

I liked the line about boring you halfway through the second paragraph. It survived the edit of the [announcement](evaluation/voice/approved.txt). The paragraph that explained a scientific result needed more work. [Compare the drafts and run the voice test](evaluation/voice/README.md).

## What the synthetic tests found

In one test, the original draft said the authors used an equation. The edited sentence explained what the equation computes. The equation was intact, and the sentence was easier to read. But the sentence no longer said the authors had used the equation. Both style judges preferred the edited draft. The first fidelity reviewer approved it too. We kept the failed example, revised the review instructions, and repeated the test against the original. The follow-up review caught the omission.

The suite uses fictional manuscripts. Its two blinded model judges assessed twelve criteria across two manuscripts. One judge preferred the edits on ten criteria, the other on nine. Each judge rated the remaining comparisons as ties. These judgments tell us how those models read those examples. Human readers have yet to evaluate them.

[Inspect the original](evaluation/fixtures/latex/sections/measure.tex) · [Rejected candidate](evaluation/results/tex-v5/manuscript/sections/measure.tex) · [Follow-up veto](evaluation/results/tex-v5-followup-review.json) · [Corrected paper](evaluation/results/tex-final/compiled.pdf)

## Editing a long manuscript

With the default Python backend, a definition buried in the last chapter can move to the first, even when the chapters live in different files. The editor proposes moves by paragraph ID. The driver checks that each source paragraph occurs exactly once after the move. You can inspect the moves in the report and compare the finished drafts in the diff.

The final reviewer needs room for both versions, the diff and the evidence. Run the planner first to see the estimated headroom. [File selection, paragraph moves and context limits](skills/beautiful-prose/references/integration.md#whole-document-editing-with-python)

## Plan a run

Check local dependencies, build the original TeX project and estimate model calls before spending any tokens. This example uses Claude Code. For Codex, omit `--engine claude`.

```sh
python3 skills/beautiful-prose/scripts/run.py --engine claude --dry-run evaluation/fixtures/latex/main.tex
```

See [planning and measurements](skills/beautiful-prose/references/integration.md#planning-and-measurements) for token counts, per-phase timings and optional cost estimates.

## Use it in a paper pipeline

The default run preserves the original and writes a separate candidate, diff, and reports. The independent reviewer sees the original, final revision, full diff, and available evidence. Any unresolved veto or unavailable reviewer blocks approval. Check both exit codes before advancing. TeX projects also need a supported TeX engine and build sandbox.

```sh
runner="$HOME/.agents/skills/beautiful-prose/scripts/run.py"
python3 "$runner" main.tex --mode academic --non-interactive --out editorial-run &&
python3 "$runner" --verify editorial-run
```

The chosen model service receives the manuscript and supporting material. Authors remain responsible for scientific correctness and any disclosure their venue requires. Codex and Claude participated in development and evaluation. The synthetic tests and the published abstract comparison are separate.

[Modes, limits, reports, and recovery](skills/beautiful-prose/references/integration.md) · [Editorial procedure](skills/beautiful-prose/references/editorial.md) · [Reproduce the trials](evaluation/README.md) · [Install and update](packaging/INSTALL.md)

## Credits and license

| Editorial technique | Upstream project |
| --- | --- |
| Conceptual sequencing and argument structure | Matt Pocock’s [Writing Beats and Writing Shape](https://github.com/mattpocock/skills) |
| Paragraph cohesion and sentence revision | Agenta’s [Style Editing](https://github.com/Agenta-AI/agenta) |
| Clarity and concision | Jesse Vincent’s [Writing Clearly and Concisely](https://github.com/obra/the-elements-of-style), with William Strunk Jr.’s early text |
| Voice and stock phrasing | Siqi Chen’s [Humanizer](https://github.com/blader/humanizer) |

The original implementation, documentation, and synthetic evaluation materials use the [MIT license](LICENSE). The published abstracts and their adaptations use [CC BY 4.0](evaluation/published/README.md). Upstream resources retain their own licenses and attribution. [Pinned sources and modifications](upstream-lock.json). The landing page uses [Instrument Serif under the SIL Open Font License](docs/assets/Instrument-Serif-LICENSE.txt).

## Development

Read the [contributor checklist](AGENTS.md#before-calling-a-change-complete) and [backend comparison](skills/beautiful-prose/references/integration.md#backend-parity) before changing either implementation. Record user-visible changes in the [changelog](CHANGELOG.md#unreleased).

Run `python3 -m unittest discover -s tests -v` from a clean checkout. The tests use temporary homes, offline fixtures and scripted model replies. The real TeX tests require pdfLaTeX, BibTeX and the OS sandbox. Use `BP_REQUIRE_TEX=1` to require them. CI also rebuilds and installs the pinned upstream materials on macOS and Linux. The live trials in [evaluation](evaluation/README.md) require authenticated CLIs and can incur usage charges.

Use `uvx ruff@0.14.10 check .` and `uvx ruff@0.14.10 format --check .` before contributing.
