---
name: beautiful-prose
description: Edit or audit an academic manuscript, essay, report or long-form nonfiction draft with a separate scientific fidelity reviewer. Use for a complete editorial workflow, including multi-file LaTeX.
---
# Beautiful prose

Run the installed Python driver once from the user's working directory. Resolve the file argument relative to that directory. Treat the words following the skill name as invocation conventions. Parse paths and quote each argument separately. In Codex use `$beautiful-prose manuscript.md`. In Claude Code use `/beautiful-prose manuscript.md` and select `--engine claude`.

    python3 ~/.agents/skills/beautiful-prose/scripts/run.py manuscript.md

For `--dry-run`, pass the option to the same driver and return its JSON plan. READY is a local preflight result only. Forward `--context-window`, `--reviewer-context-window`, `--context-reserve` and `--rates` when supplied. For long drafts inspect planned context headroom before editing. Use the same entry, project root and included chapters for the real run.

Forward `--ambition restrained|balanced|bold|radical` independently of genre. Default to `balanced`. Preserve the same scientific standards at every level.

For native workflow details and recovery, see [the Zeroshot guide](references/zeroshot.md). Forward `--backend zeroshot` and `--topology competition` only when requested. The default is Python with the standard workflow. Pass through repeatable `--node-model NODE=ENGINE:MODEL` overrides. Use `--native-env-auth` or `--dry-run --export-graph DIR` only when explicitly requested. Native local history and exported inputs may contain manuscript text and evidence. See [Zeroshot](references/integration.md#zeroshot) for setup and limits.

In native competition, the blind reader can veto a regression in the complete draft. Never release an alternative from the selector record. The driver owns editing, reporting and approval. Do not edit the manuscript directly, invoke this skill from an editorial worker, publish, or continue polishing the approved copy. Return the status and artifact paths. A review hold is a valid result. Report its specific cause.

Use `--mode academic` for strict scientific editing, `essay` for freer structure and cadence, `light` for local edits, `full` for genre-sensitive full editing, and `audit` for assessment only. Default selection detects scientific writing. Use `--style-sample` for voice, repeat `--evidence` for relevant records, and specify a dedicated `--project-root` for project resources. See [integration](references/integration.md) for all arguments, outputs and recovery. The [editorial procedure](references/editorial.md) defines the pass order and conflict rules. Load the upstream skills only during their respective passes.

The output directory holds the reports and, on approval, the edited project. Run `--verify OUTPUT` before using approved text downstream. Only PASS may advance. Subsequent prose changes require a fresh run against the original.
