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

## Backend parity

The default Python backend runs independently of Zeroshot. Both backends support Codex and Claude Code, the five editorial modes, all four ambition levels, and the same approval requirements. A successful edit on either path produces the same core reports and works with the same verifier and local comparison viewer.

| Behavior | Python | Native Zeroshot |
| --- | --- | --- |
| Planning and editing | Section edits and a paragraph move planner support longer drafts. | Editors receive whole drafts and return exact patches. Each request must fit the model. |
| Standard workflow | Python coordinates the stages and review loop. | The graph coordinates the same editorial responsibilities. |
| Competition | The CLI rejects this topology. | The graph can compare proposals in parallel. A blind reader and voice reviewer can veto the final draft even when the paragraph contest is skipped. |
| Provider selection | Editor and reviewer settings apply by role. | The same settings apply, with optional per-node overrides and native login controls. |
| Measurement and storage | The driver records worker usage and patch metrics. | The driver uses the native receipt. Available metrics differ and local graph history can retain inputs. |
| Final approval | Independent fidelity review, protected content checks and up to three repairs against the original. | Same requirements. Competition shares the three repairs across all vetoes. |

Both paths use the same local publication checks, backup and recovery rules. A failed gate prevents release. Progress through the passes, the final status, the approved files and the ability to verify them matter across backends. Different model runs can produce different prose.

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

Select a fresh output name for a repeat. The default is a unique directory beside a standalone manuscript or beside a multi-file project root. `--style-sample sample.txt` supplies author preferences. Repeat `--evidence file` for additional UTF-8 evidence. The driver also reads project bibliographies and UTF-8 CSV, TSV, JSON, Markdown and text files under data, evidence and results. For evidence in binary form, provide an authoritative text export that retains relevant values, labels and uncertainty. The runner does not infer a dataset from a figure. Its working set must fit the selected provider's context. With the Python backend, long files are edited in paragraph-aligned chunks with a global claim and argument map. The final independent reader needs the complete original, final text and diff together. Model errors or an incomplete verdict hold the run.

For a single Markdown or text file, only the entry is copied by default. Set `--project-root` to a dedicated manuscript directory to include images and other build resources. For LaTeX the default project root is the entry's parent. Literal includes and project-local TeX sources recorded during the baseline build enter the editable set. For Markdown chapters or unconventional inputs, repeat `--include relative/path` for each additional editable file. The document source files should be UTF-8. Keep outputs outside a multi-file project. The copier excludes VCS metadata, dependency environments and caches. It rejects symlinked resources and special files; stage a self-contained project first. Style samples and evidence are never editable targets unless separately designated as manuscript text.

With the Python backend, Codex workers use a new ephemeral read-only session for each request. Claude workers use headless mode, an empty built-in tool set, restricted MCP configuration and no session persistence. Neither resumes an editor conversation for review. The reviewer sees the original, final text, diff, hunk identifiers and available evidence. It does not receive the style sample, editorial argument map, previous verdict, remediation history or editor assessment. A technical discrepancy can veto even a favorable independent verdict. Up to three targeted remediation rounds follow the initial veto. Every round compares with the same original. Missing reviewer access, malformed or incomplete coverage, timeout or unresolved veto prevents release.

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

## Show previous changes

Ask “Show me the changes you made” in the same conversation. In a new session give the output directory, for example `$beautiful-prose show changes /tmp/edited` or `/beautiful-prose show changes /tmp/edited` in Claude Code. From a checkout run either command.

```sh
python3 skills/beautiful-prose/scripts/changes.py /tmp/edited
python3 skills/beautiful-prose/scripts/changes.py /tmp/edited --no-open
```

The first command opens the default browser. Both create `changes.html` beside the reports and print its file URL. The page is a private snapshot with manuscript text and notes. No server, provider, or internet connection is needed. It is separate from the sealed manuscript. Regenerate it to recheck the run. Use a trusted local output directory. If the source, approval or required backup has changed, verification stops the viewer.

- Each step covers a contiguous block of changed lines. **J** moves forward and **K** moves back. Click a passage to start there. Red strikethrough marks deletions. Green underlining marks additions. Switch between adaptive, inline and parallel views. Narrow screens stack the two versions.
- The page opens at the first change with unchanged paragraphs visible. Clear **Context** for only the edits. **Exact unified diff** preserves the source-level detail, including line endings and Markdown or LaTeX syntax. The reading view simplifies common Markdown headings, quotes, links and standalone anchors. Choose **Source** to see literal markup. Changes to markup alone remain visible. Markdown files with fenced code, plain text and LaTeX use literal source throughout. Embedded HTML never executes.
- Click an edit number or **Notes** to open the margin. Press **Escape** to close it. **Editor’s notes** contains the recorded change log and observations. A logged move can have a specific reason tied to the original paragraph. **Fidelity review** shows the independent fidelity check for the entire indicated group of edits. One check can cover several changes. The viewer never guesses why the editor changed an individual word.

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

## Whole-document editing with Python

A manuscript can span several files. Keep them in a dedicated project directory, specify the entry first, and add Markdown chapters in reading order. For example, from the parent directory, run the following command.

    python3 ~/.agents/skills/beautiful-prose/scripts/run.py article/start.md \
      --project-root article --include end.md --mode full \
      --context-window 128000 --reviewer-context-window 200000 --dry-run

Remove `--dry-run` to edit the same project. The entry and included files must fit the whole-document steps. TeX files come from literal inputs and the baseline build record. An entry fragment requires its top-level document for preflight.

The default Python backend indexes source paragraphs before editing. The ID depends on the source path, paragraph text and occurrence among identical blocks. Inserting unrelated text elsewhere leaves the IDs stable. They identify original paragraphs throughout this movement plan. Rewriting a paragraph or moving it to a new source file can change its ID on a later run.

For academic, essay and full runs with multiple chunks or multiple recognized headings, the editor can request whole-paragraph moves if at least two blocks qualify. It sees every indexed block together and returns ordered requests to place an ID before or after a stationary anchor. The driver accepts only like-format transfers and checks the resulting block sequence, including duplicate text. It rejects missing or repeated IDs, moving anchors, unknown IDs, emptied files and moves involving protected blocks. It leaves headings, recognized markup and TeX environments in place. The parser is conservative. Blank lines delimit blocks. Use a blank line after a heading to make the following paragraph independently movable. Unusual syntax and nested includes can still need manual inspection. Light and audit modes skip movement planning.

The source index and movement journal are in `report.json` under `document`. The journal describes the structural stage. Later sentence edits and reviewer corrections can change the final text. Inspect `changes.diff` for what survived. Local workers receive the global argument map and nearby context. Pass 8 receives its paired source chunk. The final document reader checks assembled multi-part drafts against the original. The independent reviewer still sees the complete original, final manuscript, diff and available evidence after all editing.

### Context limits

The default planning budget is 128,000 tokens for each worker. Set `--context-window` for the editor and `--reviewer-context-window` for a different reviewer limit. Use limits supported by your models. These flags set local checks only. The driver reserves 20,000 tokens per call for client overhead and output. Adjust with `--context-reserve`. Estimates use character and UTF-8 byte lengths. The client can tokenize differently.

Negative estimated headroom stops the job before the first inference. The driver checks the size of each actual request again before dispatch, including schemas. A larger map, diff or review packet can still hold a run after earlier calls. Automatic truncation would weaken the review, so a held run has no approved manuscript.

## Editorial ambition

Choose `--ambition` separately from genre, backend and topology. The default `balanced` keeps the standard editing instructions. The level appears in the dry run and editorial reports. Light mode keeps its limits on structure. Audit mode produces an assessment only.

| Level | What editors explore | Native competition options including the original |
| --- | --- | ---: |
| restrained | Small changes to clarity and cadence | 4 |
| balanced | The existing editorial procedure | 4 |
| bold | Alternative openings, a more deliberate rhythm and a narrative built around the consequences | 5 |
| radical | Rebuilding the explanation from its evidence and intended effect | 6 |

Python and native standard editors explore the alternatives within their existing passes. Native competition adds a narrative editor at bold and radical. At radical, a separate agent distills facts from the selected passage and its context. The radical editor receives only the resulting brief, mode and optional style sample. The brief may retain source terminology and can omit information. All candidates compete anonymously with the original. The final candidate still goes through the full independent review. Scientific fidelity and protected content retain veto authority. Competition adds voice and reading quality vetoes.

```sh
python3 skills/beautiful-prose/scripts/run.py evaluation/zeroshot/buses.md \
  --mode academic --backend zeroshot --topology competition --ambition radical --dry-run
```

A radical contest adds three model executions over a balanced contest when a suitable paragraph exists. The cost buys more alternatives. Which version people prefer remains an open question.

## Zeroshot

See [the native graph guide](zeroshot.md) for the node map, execution counts, review loop and failure handling. A plain dry run prints a plan. Adding `--export-graph` also writes a private inspection directory.

Choose `--backend zeroshot` to run a single local [Zeroshot](https://github.com/the-open-engine/zeroshot) graph. Python remains the default. **Zeroshot can store manuscript text, evidence, prompts and replies in its local run history.** Model providers process the inputs for their nodes. Use this backend only when those storage and processing conditions suit the document.

Install the tested CLI and run these examples from the checkout after the usual skill installation.

```sh
npm install --global @the-open-engine-company/zeroshot@17.8.0
zeroshot --version
python3 skills/beautiful-prose/scripts/run.py paper.md --backend zeroshot --dry-run
python3 skills/beautiful-prose/scripts/run.py paper.md --backend zeroshot \
  --topology competition --engine codex --node-model expressive=claude:claude-opus-5-5 \
  --out /tmp/edited
python3 skills/beautiful-prose/scripts/run.py --verify /tmp/edited
```

### Agents and authentication

Zeroshot starts each agent and verifier in a fresh execution session. The default Codex model is `gpt-6.3-astra`. With `--engine claude` all roles use Claude Code and `claude-opus-5-5` by default. Change these with `--model`, `--reviewer-engine` and `--reviewer-model`. A repeatable `--node-model NODE=ENGINE:MODEL` takes precedence for a single role. The dry run lists available roles under `native_agents` and validates the graph with Zeroshot. Provider availability and account access still require a real run.

The launcher removes OPENAI_API_KEY, ANTHROPIC_API_KEY and ANTHROPIC_AUTH_TOKEN from the child environment to prefer native logins. Use `--native-env-auth` to pass those variables through. The parent shell stays unchanged. Never put tokens in model names or graph files.

### Control flow

- The director reads the manuscript. Structure and craft agents propose exact patches. Light mode omits structure. Audit mode sends the unchanged manuscript to independent review.
- Competition reserves one unique plain paragraph of at most 2,000 characters. Three to five parallel agents produce alternatives. A script shuffles them with the original. The selector receives anonymous options, local context, mode and an optional sample. Its inputs omit identities and editor reasoning. An ineligible focus skips the contest. The final editor may change the selection before verification.
- A native parallel group runs the fidelity verifier and integrity checks. Competition adds an independent voice verifier and a blind reader. The fidelity verifier receives only the original, candidate, evidence, diff and hunk IDs. Active Memory and postmortem are off. Codex uses read-only settings with shell, plugins, web search and multi-agent features disabled. Claude uses an empty tool list, strict MCP configuration and disabled slash commands. The native harness controls session persistence and configuration. Use a trusted local installation.
- Native verifier signals govern a bounded loop. A rejection routes specific objections to the repair agent. Each revision goes back to fresh reviewers with the same original. Three failed repairs exhaust the loop. Invalid patches, incomplete coverage and missing terminal approval also prevent release.
- Python scripts inside the graph handle exact replacements, randomization, diff generation, protected-content checks and review records. A one-way journal copy preserves objections if the graph fails. The outer driver validates the approved byte hashes, compiles where applicable and publishes a local copy. No graph node delivers to Git or a submission service.

The native backend sends whole documents to its editors. It uses exact patches in place of the Python backend’s chunking and paragraph-ID move planner. Preflight estimates context and caps the serialized submission at 1,950,000 bytes. Large intermediate results can still exceed engine or model limits. Use Python for longer drafts. Native usage comes from the Zeroshot terminal receipt. Counts reflect observed agent executions. Per-call costs and Python patch counters are unavailable.

### Two distinct reading decisions

The selector sees shuffled passages and a little context. The same selection criteria apply at all ambition levels. The original can win. The selected paragraph can change in the final edit.

The competition reader sees the two complete drafts in random order and the genre setting. It receives no origin labels, ambition, vote history, evidence, edit rationale or diff. It must choose LEFT, RIGHT or TIE with specific observations. A script maps the vote to the original or candidate. A clear preference for the original vetoes the candidate. A tie allows the candidate to proceed if every other check passes. A malformed vote or a preference between identical texts stops the graph. The native loop shares one budget of three repairs across all vetoes. Each round draws a new order and uses fresh reviewers.

See `rounds[].quality` in `semantic-verification.json` for the hidden assignment, vote, preference and verdict. The sibling `verdict` field still refers to scientific fidelity. Use the overall status and `--verify` to decide whether to advance. A reader approval is a model judgment. Only the complete candidate has been through the gates. Never publish an unreviewed alternative from the contest record.

### Inspect or reuse the graph

Add `--dry-run --export-graph /tmp/private-prose` to a native edit command. Choose a new directory outside the project. This writes the validated graph, host-specific runtime and input, including private source material and pinned editorial references. Keep these files private. The scripts use absolute paths on the exporting machine. To validate independently in an empty workspace, run the following there with the exported files.

```sh
cd /tmp/private-prose
mkdir work
zeroshot run --title "Prose check" --workspace --cwd work --no-environment \
  --graph graph.json --runtime-config runtime.json --input input.json --validate-only
```

A direct graph run returns a candidate and review journal. Only the Beautiful Prose driver performs final source checks, compilation, backup and publication. Inspect `report.json` for the native run ID, nodes, usage, model assignments and blind selection. See [the recorded example](../../../evaluation/zeroshot/README.md).
