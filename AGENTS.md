# Beautiful Prose contributor guide

## Two implementations

Start with `skills/beautiful-prose/SKILL.md` and `references/integration.md` inside that skill. The shared entry point is `skills/beautiful-prose/scripts/run.py`.

* The Python backend is the default. `workers.py` starts fresh model clients, applies anchored edits section by section and uses `document.py` for paragraph moves. The Python review loop lives in `run.py`. Preserve its ability to run without Zeroshot.
* The native Zeroshot backend compiles one graph in `orchestration.py`. Zeroshot runs the agents, branches, joins, verifier signals and bounded repair loop. Use `native_checks.py` for deterministic script operations. Keep model execution in native agent bindings. The standard and competition topologies share this backend.
* Both paths use `references/editorial.md`, `ambition.py`, protected-content checks, compilation, file hashes and local publication. Check both paths when changing shared behavior. Record intentional differences in the integration guide.

See [the native graph guide](skills/beautiful-prose/references/zeroshot.md) for node boundaries and [the interactive map](docs/graph.html) for the reader view. When changing agent roles, routing or budgets, check both against the exported graph. Historical replays describe the versions that produced them.

## Review boundaries

A fresh scientific reviewer must see the original, final candidate, complete diff, hunk IDs and supplied evidence. Keep editorial rationale, prior votes, ambition settings and repair history out of that packet. An incomplete verdict, unresolved veto or mismatched seal prevents release. Compare every repair against the original. Never edit approved prose. Keep the original eligible in blind competitions. The final quality reader receives only two anonymous drafts and mode. Keep its verdict independent of the selector and scientific review. Treat human preferences, model preferences and verified invariants as separate evidence.

## Local checks

Run from the repository root.

```sh
uvx ruff@0.14.10 check .
uvx ruff@0.14.10 format --check .
python3 -m unittest discover -s tests -v
```

Check skips. Native control-flow tests require the local Zeroshot CLI. They substitute scripted model replies and use the real graph engine. For an explicit live run use the fictional fixture in `evaluation/zeroshot/`. See its README for provider calls and the repair challenge. Keep manuscript exports, credentials and private run histories out of Git. The installed skill may point at a different checkout. Check the path before testing.
