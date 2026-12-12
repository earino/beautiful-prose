# Installation validation

Validated on December 12, 2026 using Codex CLI 0.177.1 and Claude Code 2.1.345 on macOS.

- The installed Codex skill-creator validator accepted all five upstream Codex copies. PyYAML 6.0.3 parsed both client variants. For each skill, the text after the YAML metadata was identical to its pinned upstream source. The repaired Agenta description matched the original description string. All relative file links and Markdown anchors resolved.
- Default installation verified twelve user discovery links. A second installation left them unchanged. A collision injected into a temporary home preserved the user file and the installer created no preceding links.
- A clean network reconstruction fetched only the 13 allowlisted upstream file entries (including repeated licenses for the two Matt Pocock skills). The installer verified source and output hashes for each skill. Repeating the reconstruction using the explicitly checked-out commits produced the same bytes. Staging an update from the pinned Agenta commit reproduced its two installed trees and the lock byte-for-byte.
- The Codex app server's `skills/list` endpoint discovered all six with no matching load errors. On a neutral prompt, `codex debug prompt-input` included Beautiful Prose and none of the five explicit-only upstream skills.
- A fresh Claude Code non-interactive session enumerated all six in its slash-command catalog. Explicit `/writing-beats` loaded the upstream instructions. In a separate fresh session, the model attempted a `Skill` tool call for `writing-beats`. Claude Code rejected the call because its metadata requires explicit invocation. All five Claude metadata files have the same invocation setting.
- These checks cover installation, discovery and selection. Editorial behavior, reviewer independence, compilation and failure-path tests are separate from these installation checks.
