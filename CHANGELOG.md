# Changelog

## Unreleased

### Adaptive edit viewer

- Ask “Can you show me the changes you made?” in Codex or Claude Code to [open a verified comparison](skills/beautiful-prose/references/integration.md#show-previous-changes) in your browser. The viewer runs locally without a model call.
- [Adaptive view](docs/assets/adaptive-view.png) shows small edits inline and larger rewrites side by side. Switch layouts, hide unchanged passages, or inspect the Markdown source and exact diff.
- Adaptive view now keeps a passage inline when an insertion or deletion leaves most of the shorter version intact. This avoids repeating unchanged sentences across two columns.
- Use **J** and **K** to step through changes. Select a margin number to see the reviewer’s comments and any recorded reason for a paragraph move.

### Editing and evaluation

- Choose [editorial ambition](skills/beautiful-prose/references/integration.md#editorial-ambition) independently of genre.
- Run the optional [native Zeroshot backend](skills/beautiful-prose/references/zeroshot.md). In competition mode, a blind reader can veto the revised draft and trigger a repair.
- Inspect [80 blind votes](evaluation/reader/README.md) and [watch a recorded repair in 3D](https://earino.github.io/beautiful-prose/replay.html).

## Previous releases

See the [v0.4.0 release notes](https://github.com/earino/beautiful-prose/releases/tag/v0.4.0).
