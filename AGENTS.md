# Beautiful Prose contributor guide

## Before calling a change complete

Apply this checklist to direct commits as well as pull requests. Start by identifying the behavior a user will see. Include the implementation, tests, and affected documentation in the same change.

1. **Keep the backends in sync.** Implement shared features and fixes in Python and native Zeroshot. Check both native topologies where relevant. Prefer a shared implementation for common behavior. Use the [backend comparison](skills/beautiful-prose/references/integration.md#backend-parity) to distinguish intentional differences from missing work. A limitation in one backend is a gap to fix or disclose. Never silently fall back to another backend or weaken a gate to make a test pass.
2. **Test the same outcome.** For each shared behavior, add or extend a paired regression case in `tests/test_gate.py` or the relevant shared suite. Compare observable outcomes with controlled inputs. Model wording, scheduling, and cost can differ. For a backend-specific capability, test its supported path and what happens when someone requests it elsewhere. Explain the reason, supported combinations and user impact in the comparison. Call out any remaining gap before claiming parity.
3. **Maintain [CHANGELOG.md](CHANGELOG.md).** For every user-visible change, add or amend an entry under **Unreleased**. State what changed, who can use it, and any migration or compatibility impact. Include behavior fixes, safety gates, defaults, CLI flags, report fields and installation changes. Internal refactors, tests and typo fixes need no filler entries. Preserve released history. At release, move the relevant entries under the actual version and date, retain an Unreleased section, and match the release notes to the tag.
4. **Follow the user path.** Update the README examples, skill instructions for both clients, integration guide, installation guide and Pages content wherever the change affects them. Check examples against the checkout. For UI changes, inspect desktop and phone layouts. Recapture affected screenshots from the actual viewer with a verified public fixture. Check captions, alt text and links. Keep private drafts and local metadata out of public assets.
5. **Keep versions and evidence accurate.** Match `pyproject.toml` to the runner version. When changing the supported Zeroshot version, test the exact CLI and align CI, install commands, operator guide and compatibility checks. Review the graph, costs, defaults and replay when routing changes. Preserve historical versions, ballots, timings and failures. Label old examples and record new evidence separately when making a new claim.
6. **Report what was checked.** Include both backend results, skipped dependencies, intentional differences, and the documentation and changelog impact in the handoff. Distinguish scripted tests from live model runs. State what remains local and what was published.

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
python3 evaluation/ambition/replay.py
python3 evaluation/reader/replay.py
git diff --check
```

For a focused comparison run `python3 -m unittest discover -s tests -k backend_parity -v`. Check skips. A skipped native test gives no evidence of parity. CI requires the native CLI on Python 3.14. Native control-flow tests require the local Zeroshot CLI. They substitute scripted model replies and use the real graph engine. For an explicit live run use the fictional fixture in `evaluation/zeroshot/`. See its README for provider calls and the repair challenge. Keep manuscript exports, credentials and private run histories out of Git. The installed skill may point at a different checkout. Check the path before testing.
