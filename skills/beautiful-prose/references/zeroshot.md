# Operating the native Zeroshot graph

[Explore the graph](../../../docs/graph.html) · [Install and validate](../../../packaging/INSTALL.md) · [CLI options and reports](integration.md#zeroshot)

Choose a workflow by the decision you want to test.

| Need | Use | Trade-off |
| --- | --- | --- |
| Edit a long draft in sections or plan paragraph moves | Default Python backend | The final review still needs both full drafts and the diff. |
| Run a whole draft through a native graph with a scientific veto | `--backend zeroshot` | Each editing stage must fit its input in one request. |
| Compare competing openings or let a blind reader veto a worse draft | Add `--topology competition` | More sessions, more input tokens and an additional voice check. Only one paragraph gets competing proposals. |

Ambition changes how far editors can explore. It does not lower the threshold for approval. Standard keeps the same roles at all four levels. Competition changes the mix of proposals. Neither a model preference nor a successful run establishes what human readers will enjoy.

## Inspect before spending

Run from the checkout with the pinned skills and Zeroshot 17.8.0 installed. Use a fictional fixture first.

```sh
work=$(mktemp -d)
python3 skills/beautiful-prose/scripts/run.py evaluation/zeroshot/buses.md \
  --mode academic --backend zeroshot --topology competition \
  --ambition radical --dry-run --export-graph "$work/graph"
ls "$work/graph"
```

Open `graph.json` for the branches, parallel groups and loop guards. Read `runtime.json` for model bindings and script commands. Before sharing files, check [privacy and data handling](#privacy-and-data-handling). The export contains host-specific paths. Regenerate it on the target machine. READY confirms local planning and validation. It cannot confirm account access or available quota.

For a **live, billable** edit, use a fresh output path. The example uses the default balanced ambition. Add `--engine claude` to use Claude Code for all model roles. [Provider selection and authentication](integration.md#agents-and-authentication) cover overrides.

```sh
python3 skills/beautiful-prose/scripts/run.py evaluation/zeroshot/buses.md \
  --mode academic --backend zeroshot --topology competition \
  --out "$work/result" &&
python3 skills/beautiful-prose/scripts/run.py --verify "$work/result"
```

The Python driver starts one local graph. Zeroshot starts the model sessions and routes their outputs.

## Privacy and data handling

- **Planning.** A plain `--dry-run` makes no model calls. Adding `--export-graph` writes a directory on your computer. Its `input.json` includes the manuscript. To share a reproducible example, export a fictional fixture such as `evaluation/zeroshot/buses.md`.
- **Live editing.** Zeroshot runs locally and sends each model its assigned inputs. For example, the fidelity reviewer receives both drafts, the diff, hunk IDs and any evidence you supply. Check that the selected providers can process those materials under your research agreement.
- **Local history.** Zeroshot can retain text, evidence, prompts and replies in its own run history. This history is separate from the export and output directories. Disabling active memory and postmortem does not disable that history.

## Read the graph

The diagram groups deterministic scripts with the stages they serve. The dashed path applies only to competition. Standard goes straight from structure to craft.

```mermaid
flowchart TD
    D[Director] --> S[Structure]
    S -->|Standard| C[Craft]
    S -. Competition .-> L{Eligible paragraph?}
    L -->|No| C
    L -->|Yes| P[Parallel proposals]
    P --> B[Shuffle with original and select]
    B --> C
    C --> F[Final edit]
    F --> A[Apply patch and compute diff]
    A --> R[Independent parallel checks]
    R --> V{All required votes clear?}
    V -->|Yes| H[Python verifies files and build]
    V -->|Veto with budget| T[Targeted repair]
    T --> A
    V -->|Exhausted or invalid| X[Hold]
```

1. **Map and sequence.** The director records claims, dependencies and concerns. Structure handles passes 1–3. It leaves the reserved paragraph intact. Light mode bypasses structure. Audit uses standard only and reviews the original without editing or repairing it.
2. **Choose a passage.** In competition, `locate` checks a unique plain paragraph of at most 2,000 characters. An unsuitable paragraph skips this contest alone. Editors get up to 800 characters on each side for context. At radical ambition, `distill` first prepares notes. The radical writer receives only those notes, the mode and any sample. A script shuffles the proposals with the original. The selector picks one unchanged without seeing authors or explanations.
3. **Assemble.** Craft handles passes 4–7 and preserves the selection. Final handles passes 8–9 and can change it. Local scripts apply exact replacements, build the full diff and identify its hunks. The assembled draft is the one that must earn approval.
4. **Review.** Each model starts a fresh session. The table below describes the review boundary. A script records the decisions, objections and candidate hashes. Any required veto blocks approval.
5. **Repair.** The repair agent receives the original, candidate and objections. It replaces the final edit stage on retries. The graph recomputes the diff and repeats all checks against the original. There are three repairs total, shared across reviewers. Invalid output can stop the run immediately.
6. **Verify locally.** After graph approval the driver checks the terminal record, journal, diff and hashes, then checks the required build and local output. Only a verified PASS qualifies for downstream use. Editing the approved bytes invalidates approval. No graph step submits or publishes a manuscript.

| Check | Input and authority |
| --- | --- |
| Fidelity | Original, candidate, evidence, complete diff and hunk IDs. Reconstructs original claims and checks every change. No editor reasoning, previous votes or ambition. Reports existing scientific issues separately. |
| Integrity | A local script compares protected content. Preserving tokens alone cannot detect two treatments trading results. |
| Voice, competition only | Original, candidate and any sample. Can object to invented experience or distortion of the author’s stance. |
| Reader, competition only | Two full drafts in random order and the mode. A separate script decodes the choice. Preference for the original vetoes the edit. A tie permits the other checks to decide. A preference between identical texts is invalid. |

## Estimate the work

These are first-round model executions for an academic edit with an eligible paragraph. They exclude scripts, builds, retries and follow-up judging.

| Workflow | Proposals besides original | Executions |
| --- | --- | ---: |
| Standard | None | 5 |
| Competition, restrained or balanced | Conservative, expressive, explanatory | 11 |
| Competition, bold | Adds narrative | 12 |
| Competition, radical | Adds narrative, a brief and a writer working from the brief | 14 |

Each complete repair round adds two executions in standard or four in competition. Parallel calls can reduce waiting time while still consuming tokens. Native preflight caps the serialized submission at 1,950,000 bytes. Intermediate results and the final review can still exceed context limits.

## Investigate a hold

- **No graph starts.** Read the dry-run plan. Check CLI versions and requested role names. For an authentication failure, check the selected provider login. The launcher prefers local logins unless you opt into environment credentials.
- **The contest is missing.** Look for `locate` and `skip`. A skipped contest still requires the voice and reader decisions in competition.
- **A veto repeats.** Read each round of `semantic-verification.json` and the complete `changes.diff`. Check the first objection against the source. If the underlying science needs correction, return it to substantive review and start a new run from the corrected manuscript.
- **Graph approval but no release.** Inspect `report.json` and `compilation.json`. Treat a missing report, failed verification, REVIEW_REQUIRED or FAIL as a stop. Never promote staging files. For an interrupted in-place operation use [backup recovery](integration.md#in-place-mode-and-recovery).

## What the tests taught us

**Trace a rejection before calling a graph native.** Our first implementation used scripts to hand work back to Python. Following a veto exposed where the real control flow lived. The [graph compiler](../scripts/orchestration.py) now declares the review loop. [Local checks](../scripts/native_checks.py) handle deterministic operations. Keep new model roles in native bindings.

**Test one veto at a time.** Our first planted defect triggered two objections. The [shelf interval test](../../../evaluation/ambition/records/quality.json) kept the wording fixed and moved the definition. Only the reader objected. The recorded repair returned the exact original. The [bus test](../../../evaluation/zeroshot/README.md) examines a different failure and predates this reader.

**Account for rejected options.** One writer added a memory the author never described. The selector passed over it. The final reviewers never saw it. Keep proposal quality separate from release quality when interpreting [the study](../../../evaluation/ambition/README.md).
