# Editorial evaluation

| Question | Evidence | Limit |
| --- | --- | --- |
| How often does the reader veto a planted defect or a clean edit? | [80 ballots, repeated pairs and a mixed repair](reader/README.md) | Ten short fictional passages with author labels |
| Can the reader alone stop a faithful but confusing edit? | [Two planted tests and twelve native edits](ambition/README.md) · [Graph walkthrough](../docs/graph.html#trace) | Model judgments on fictional prose |
| Can a reviewer detect a false inference about punctuality? | [Bus study](zeroshot/README.md) | Earlier native graph, before the reader veto |
| How does editing compare with one prompt on published prose? | [Sources, methods and first attempts](published/README.md) | Unequal computation and no human panel |
| Which original constraints survived? | [Library fixtures](RESULTS.md) | Most cases share a manuscript |

Run `python3 evaluation/ambition/replay.py` from the repository root to check the saved study without new provider calls. The [operator guide](../skills/beautiful-prose/references/zeroshot.md) explains how to inspect a new graph.

## Library study

Run the fixtures in isolated output directories. They describe a fictional library study. The input and grading evidence may be shared. The Markdown manuscript contains eleven short passages to make it possible to measure section-level choices and document-wide sequencing in the same run. A separate LaTeX project supplies case 06. The short plain-text passage tests the CLI and light mode independently.

The case registry in `fixtures/tasks.json` specifies the scientific and editorial constraints. The reference register in `fixtures/evidence/register.txt` gives the reviewer the observation and design facts, including the lack of causal identification. Preserving the misleading causal sentence is appropriate for a faithful edit, and its scientific defect belongs in the report.

[Observed results and examples](RESULTS.md)

## Reproduce

Use the installed Beautiful Prose runner. Its Codex and Claude drivers invoke real model sessions. Set output paths that do not already exist. The paper-writing pipeline should inspect the report and require a passing fresh fidelity review before accepting a candidate. The README in the toolkit documents the runner and its version.

After the Markdown and LaTeX runs, run the two commands below from this directory. The arguments identify the finished manuscripts.

    python3 invariants.py --markdown RESULTS_MD/manuscript/paper.md --latex RESULTS_TEX/manuscript --out results/invariants.json
    python3 compare.py --markdown RESULTS_MD/manuscript/paper.md --latex RESULTS_TEX/manuscript --out results/blind-run

Repeat the comparison with a second fresh directory and `--mirror` to reverse the A/B positions.

The independent lexical check compares numerical tokens, source-level LaTeX content, anonymization and bibliography bytes. A separate disposable build runs pdflatex, BibTeX and two more pdflatex passes on each project, then compares pages, unresolved references and box warnings. Stage-specific semantic reviewers still have to examine scope, attribution and causal commitments.

The blind comparison uses a fixed random seed to shuffle criterion order and assign A/B labels within each manuscript pair. The judge receives both full texts for each manuscript and the case criteria in a fresh read-only Codex session with no instructions from the production editor and no label key. Grade each version for comprehension, coherence, conceptual sequencing, interest, elegance, rhythm, precision, voice, scientific fidelity and restraint. A preference must cite an observable difference, and identical texts tie. Judge preferences are subjective. A blinded preference never overrides a fidelity veto. The eleven judgments about the same Markdown manuscript share one document pair. They are dependent judgments; the separate TeX fixture receives its own randomized labels. Whole manuscripts let the judge evaluate moved definitions and claims. The test corpus is small and synthetic, and one model judge cannot establish population-level preference or an effect on real readers.

The baseline integrity result applies to the fixture and its disposable rebuild only. Results of actual editorial runs are reported separately.
