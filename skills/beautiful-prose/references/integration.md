# Running Beautiful Prose

Use Python 3.10 or later on macOS or Linux. Install and authenticate a supported Codex CLI or Claude Code CLI. The runtime uses Python's standard library. The project includes an independent review worker in the same CLI by default. Choose a different engine or model for that worker with `--reviewer-engine` and `--reviewer-model`. Select a supported editor model with `--model`. If you change providers, select an appropriate reviewer model separately. Model requests include manuscript text and the selected supporting material. Use an account and processing policy suitable for the manuscript. The driver creates local files. It contains no publisher, submission service, or manuscript repository uploader.

## Interactive conventions

In Codex, invoke any of the following:

    $beautiful-prose paper.tex
    $beautiful-prose manuscript.md
    $beautiful-prose --mode academic main.tex
    $beautiful-prose --mode essay article.md
    $beautiful-prose --mode light main.tex
    $beautiful-prose --mode full paper.tex
    $beautiful-prose --mode audit main.tex

Use `/beautiful-prose` in Claude Code. The invoking agent passes the arguments to the driver. Invoking a skill by name is a client convention; the Python driver implements argument parsing. TeX preflight requires the top-level document in every mode. A standalone fragment returns REVIEW_REQUIRED before inference. Audit delivers an assessment and a byte-identical copy when approved.

## Pipeline

Run after scientific and methodological review and substantive revisions. Pass experimental records to preserve statistical interpretation. The final gate inside this stage is independent of the editor. Downstream substantive scientific review and final venue validation remain distinct steps. The driver never changes data, analysis scripts or experiments. Feed the approved source tree to final production only when both the run and its verifier exit zero.

    editor="$HOME/.agents/skills/beautiful-prose/scripts/run.py"
    python3 "$editor" paper/main.tex --project-root paper --mode academic \
      --evidence results/estimates.csv --page-limit 12 --non-interactive --out edited-run &&
    python3 "$editor" --verify edited-run

For a standalone Markdown example from this installation:

    cd beautiful-prose  # from the parent of the public checkout
    python3 skills/beautiful-prose/scripts/run.py evaluation/fixtures/markdown/paper.md \
      --mode academic --engine codex --evidence evaluation/fixtures/evidence/register.txt \
      --out "$HOME/beautiful-prose-example"
    python3 skills/beautiful-prose/scripts/run.py --verify "$HOME/beautiful-prose-example"

Select a fresh output name for a repeat. The default is a unique directory beside a standalone manuscript or beside a multi-file project root. `--style-sample sample.txt` supplies author preferences. Repeat `--evidence file` for additional UTF-8 evidence. The driver also reads project bibliographies and UTF-8 CSV, TSV, JSON, Markdown and text files under data, evidence and results. For evidence in binary form, provide an authoritative text export that retains relevant values, labels and uncertainty. The runner does not infer a dataset from a figure. Its working set must fit the selected provider's context. Long files are edited in paragraph-aligned chunks with a global claim and argument map. The final independent reader needs the complete original, final text and diff together. Model errors or an incomplete verdict hold the run.

For a single Markdown or text file, only the entry is copied by default. Set `--project-root` to a dedicated manuscript directory to include images and other build resources. For LaTeX the default project root is the entry's parent. Literal includes and project-local TeX sources recorded during the baseline build enter the editable set. For Markdown chapters or unconventional inputs, repeat `--include relative/path` for each additional editable file. The document source files should be UTF-8. Keep outputs outside a multi-file project. The copier excludes VCS metadata, dependency environments and caches. It rejects symlinked resources and special files; stage a self-contained project first. Style samples and evidence are never editable targets unless separately designated as manuscript text.

Codex workers use a new ephemeral read-only session for each request. Claude workers use headless mode, an empty built-in tool set, restricted MCP configuration and no session persistence. Neither resumes an editor conversation for review. The reviewer sees the original, final text, diff, hunk identifiers and available evidence. It does not receive the style sample, editorial argument map, previous verdict, remediation history or editor assessment. A technical discrepancy can veto even a favorable independent verdict. Up to three targeted remediation rounds follow the initial veto. Every round compares with the same original. Missing reviewer access, malformed or incomplete coverage, timeout or unresolved veto prevents release.

## Artifacts and exit status

- `manuscript/` contains the approved source copy, with the original relative paths. `compiled.pdf` is the fresh build of an approved LaTeX entry; use that PDF in preference to any pre-existing build product in the copied tree.
- `editorial-report.md` records observations, reported interventions, scientific concerns and outstanding issues. `report.json` contains the machine-readable result, source and destination, pass history and pinned upstream versions.
- `changes.diff` is a unified diff. A held run may retain the last reviewed diff for diagnosis. Its presence does not indicate approval.
- `semantic-verification.json` records the independent inventory, hunk checks, objections and hash identities for each round. `compilation.json` records the baseline and final engine, warnings, page counts and unresolved build issues.
- PASS (0) requires a fresh fidelity approval, matching hashes and a satisfactory compile when applicable. It describes fidelity of the edit, not correctness of the underlying research. Read pre-existing scientific concerns before release.
- REVIEW_REQUIRED (2) means a reviewer, preservation check or build could not clear the result. FAIL (1) means an operational or input error. A caller must treat both as a stop. A forcibly terminated process can leave an initial nonpassing report and staging files; never use staging files for publication.
- Before any downstream step, run `--verify OUTPUT`. This checks source and approved bytes and required reports. The seals detect changes within the workflow. They are integrity hashes, not third-party signatures. A new prose edit needs a new editorial run against the original.

Builds run in separate disposable directories. TeX supports pdflatex, xelatex and lualatex and invokes bibtex or biber as needed. macOS sandbox-exec or Linux bwrap is required for a sandboxed build. Unavailable tools, unresolved references, new overfull warnings or a supplied page limit violation prevent release. Page counts and log diagnostics cannot establish that every float looks right. Use the generated PDF for the venue's visual check.

A passed review can leave a strong draft intact. Check `text_outcome` in `report.json` for `EDITED` or `UNCHANGED` after verification. An ambiguous correction consumes one of the three allowed attempts. The runner discards that correction batch and asks the editor for an exact match against the same candidate. Each successful repair goes back to a fresh reviewer. If the attempts run out, the runner returns `REVIEW_REQUIRED`.

## In-place mode and recovery

Add `--in-place` only when the caller wants the source replaced. In-place mode stages the full candidate, obtains approval, verifies source hashes, and backs up each file to be changed under `OUTPUT/backup/`. Each individual replacement is atomic. The runner locks cooperating in-place runs on the project directory; ordinary author edits are checked by hashes. A group of files does not change atomically for unrelated readers. Keep output and backups until downstream verification completes.

If a hard interruption leaves `in-place-journal.json`, run `python3 "$editor" --recover OUTPUT`. Known old or new versions are restored from verified backup bytes. Unexpected third-party modifications stop recovery for manual reconciliation. For an intentional undo after a completed transaction, use the saved backup files and the paths in `in-place-applied.json`. Restoring or otherwise editing approved files invalidates in-place verification. The default separate-copy mode requires no rollback.

## Planning and measurements

Run the same input and options with `--dry-run` before scheduling a job. It checks the pinned dependencies and CLI executables, stages a temporary copy and performs the baseline build, including bibliography and sandbox checks where applicable. It prints a JSON plan to standard output. It does not authenticate, run a model or create a release directory. READY (0) means local checks succeeded. A normal run and hash verification are still required. Common holds include missing executables, an unsupported TeX fragment or unresolved references. Choose a new output directory even when planning. Use `--version` to identify the runner.

    python3 skills/beautiful-prose/scripts/run.py --dry-run evaluation/fixtures/latex/main.tex

The estimate assumes a first approval, the initial chunk count, a typical map and a diff the size of one input. New chunks, retries and repairs can change call counts. For a planning cost, set explicit model names and supply `--rates rates.json` with your own rates in USD per million tokens. This example uses fictional prices.

    {"example-model":{"input":2,"cached":0.5,"write":2.5,"output":8}}

Planning assumes uncached inputs, 16,000 tokens of CLI overhead per call and 1,000 output tokens per call. Check `report.json` after completion. Its local `metrics` object records worker calls, build times, elapsed seconds, token counts, costs and edit operations. Several editorial passes share a single model request. The phase totals measure each group once. Provider-reported input includes cached reads and cache writes. These subsets must not be added again. Claude's CLI cost estimate takes precedence over supplied rates. An incomplete price or token record leaves the relevant total null. The CLI may omit the served model name, particularly in Codex JSON events. The requested model and reported model remain separate. Use explicit model flags for reproducible selection.

Edit counts refer to individual operations proposed in response batches. Applied operations can be superseded later. Rejected batches contribute to rejected operations. Restorations count repairs that reintroduce a verbatim source span. Inspect the final diff for the net effect. The semantic report records each veto, automated discrepancy and correction request. Worker prompts and raw CLI events are excluded from metrics. The reports, diffs and source copies themselves contain manuscript material.

## Whole-document editing in v0.4.0

A manuscript can span several files. Keep them in a dedicated project directory, specify the entry first, and add Markdown chapters in reading order. For example, from the parent directory, run the following command.

    python3 ~/.agents/skills/beautiful-prose/scripts/run.py article/start.md \
      --project-root article --include end.md --mode full \
      --context-window 128000 --reviewer-context-window 200000 --dry-run

Remove `--dry-run` to edit the same project. The entry and included files must fit the whole-document steps. TeX files come from literal inputs and the baseline build record. An entry fragment requires its top-level document for preflight.

The driver indexes source paragraphs before editing. The ID depends on the source path, paragraph text and occurrence among identical blocks. Inserting unrelated text elsewhere leaves the IDs stable. They identify original paragraphs throughout this movement plan. Rewriting a paragraph or moving it to a new source file can change its ID on a later run.

For academic, essay and full runs with multiple chunks or multiple recognized headings, the editor can request whole-paragraph moves if at least two blocks qualify. It sees every indexed block together and returns ordered requests to place an ID before or after a stationary anchor. The driver accepts only like-format transfers and checks the resulting block sequence, including duplicate text. It rejects missing or repeated IDs, moving anchors, unknown IDs, emptied files and moves involving protected blocks. It leaves headings, recognized markup and TeX environments in place. The parser is conservative. Blank lines delimit blocks. Use a blank line after a heading to make the following paragraph independently movable. Unusual syntax and nested includes can still need manual inspection. Light and audit modes skip movement planning.

The source index and movement journal are in `report.json` under `document`. The journal describes the structural stage. Later sentence edits and reviewer corrections can change the final text. Inspect `changes.diff` for what survived. Local workers receive the global argument map and nearby context. Pass 8 receives its paired source chunk. The final document reader checks assembled multi-part drafts against the original. The independent reviewer still sees the complete original, final manuscript, diff and available evidence after all editing.

### Context limits

The default planning budget is 128,000 tokens for each worker. Set `--context-window` for the editor and `--reviewer-context-window` for a different reviewer limit. Use limits supported by your models. These flags set local checks only. The driver reserves 20,000 tokens per call for client overhead and output. Adjust with `--context-reserve`. Estimates use character and UTF-8 byte lengths. The client can tokenize differently.

Negative estimated headroom stops the job before the first inference. The driver checks the size of each actual request again before dispatch, including schemas. A larger map, diff or review packet can still hold a run after earlier calls. Automatic truncation would weaken the review, so a held run has no approved manuscript.

## Zeroshot

The optional scheduler uses [The Open Engine Company’s local graph engine](https://github.com/the-open-engine/zeroshot). Install the tested release on your PATH. Skip this step for the default Python scheduler.

```sh
npm install --global @the-open-engine-company/zeroshot@17.8.0
zeroshot --version
python3 skills/beautiful-prose/scripts/run.py paper.md --backend zeroshot --dry-run
python3 skills/beautiful-prose/scripts/run.py paper.md --backend zeroshot --topology competition --out /tmp/edited
python3 skills/beautiful-prose/scripts/run.py --verify /tmp/edited
```

Select the scheduler and the model client independently. For Claude Code alone add `--engine claude`. The graph runtime uses script bindings only. Its default harness metadata does not start Codex. The dry run checks the scheduler version and estimates calls assuming a contest runs, without executing the graph. Use Zeroshot 17.x. An incompatible or missing scheduler stops the run before inference. No automatic fallback or installation occurs.

* `--backend zeroshot` uses the standard pass order. The graph schedules the director, structure, craft and final reading stages as applicable. A second graph runs protected-content checks and independent fidelity review in parallel.
* Add `--topology competition` to reserve one unique plain paragraph of at most 2,000 characters for three parallel edits. The director chooses the passage. The selector receives a randomized list including the original, nearby context, mode and optional style sample. It cannot see labels, edit rationales or the claim inventory. It must choose one entry unchanged. If the selection cannot be located safely, the report records a skipped contest and ordinary editing continues. Light mode preserves structure. Audit mode supports standard only.
* The final pass can still revise the chosen text. Only the assembled draft goes to the approval graph. A voice reviewer can veto invented experience or distorted voice. A separate reader offers advice. Neither receives the selector’s reasoning. The scientific reviewer retains its own veto. The Python driver coordinates up to three repairs and launches a new review graph against the original after each valid repair. Review failure or missing graph completion prevents publication.

Zeroshot runs locally in an empty temporary workspace with no delivery nodes. Script steps signal the parent process through private files. The parent starts isolated model clients, checks expected node order and requires a successful terminal receipt. Run history in Zeroshot can contain node names, local helper paths and timing. Manuscripts and worker replies travel through the driver and model providers. Treat the output folder as private. In competition mode `report.json` contains all candidate paragraphs plus their origins, selection and graph IDs. The semantic report records voice decisions and advisory observations by round. The recorded choice can differ from the final approved wording.

A contest adds six model calls before retries. Three may run at once. Allow for provider limits and the cost of sending reference material to all three editors. A whole draft must still fit the independent reviewer’s context. See [the recorded example](../../../evaluation/zeroshot/README.md).
