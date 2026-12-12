# Install or verify the editorial skills

Keep the entire toolkit at a stable path. Run this command from its top-level directory to register all six skills for your user account. The installer uses Python 3.9 or later and the standard library. Use Python 3.10 or later for the editorial runner on macOS or Linux.

```sh
python3 packaging/install.py --rebuild .
python3 packaging/install.py
```

Codex discovers the six directories in `~/.agents/skills`. Claude Code discovers them in `~/.claude/skills`. Open a fresh session to reload its catalog. Use `$beautiful-prose main.tex` in Codex or `/beautiful-prose main.tex` in Claude Code. The five upstream techniques require explicit invocation in both clients. Their instruction bodies remain identical. Claude uses a separate frontmatter variant because its invocation setting is outside the Codex frontmatter schema. All discovery links point to this toolkit, so leave it in place. The project includes only the named skills and required reference, attribution and UI files.

Re-running the installer checks SHA-256 digests and skips the same links. It checks every destination before creating any link, refuses a conflicting or customized skill, and never replaces an existing directory. If you have a collision, choose a backup location and reconcile the existing skill yourself before rerunning. Use `--home /path/to/empty-test-home` to test registration without changing your active account.

## Check the runtime

Registration installs no model clients. Sign in to Codex or Claude Code. Python is the default backend. For Claude alone, add `--engine claude` to the planning command below.

```sh
python3 skills/beautiful-prose/scripts/run.py --version
python3 skills/beautiful-prose/scripts/run.py evaluation/zeroshot/buses.md --dry-run
```

For the optional native graph, install the tested Zeroshot CLI with npm and validate the competition workflow.

```sh
npm install --global @the-open-engine-company/zeroshot@17.8.0
zeroshot --version
python3 skills/beautiful-prose/scripts/run.py evaluation/zeroshot/buses.md \
  --backend zeroshot --topology competition --dry-run
```

A READY plan checks local dependencies and graph validation for the selected backend. It cannot confirm provider access. Live runs send text to providers. Zeroshot can also retain it locally. [Inspect the graph and review storage conditions](../skills/beautiful-prose/references/zeroshot.md) before using a private draft.

## Reproduce the pinned upstream copies

`upstream-lock.json` identifies each upstream repository, exact commit, selected paths, license, local modifications, installation date and both source and output SHA-256 digests. The public repository fetches the pinned resources once with the reconstruction command above. Registration and editorial runs then use those files on disk. Neither operation checks for upstream updates.

```sh
python3 packaging/install.py --rebuild /tmp/editorial-source-check
```

This opt-in reconstruction downloads only the named files from the exact commits, checks their hashes, reproduces the local metadata adjustments and checks the resulting files against the lock. A second run accepts an identical reconstruction. Changed files cause an error. For an offline rebuild, supply `--from-checkouts DIR`; place inspected checkouts named `skills`, `agenta`, `the-elements-of-style` and `humanizer` inside that directory at the listed revisions.

## Deliberate updates

1. Preserve a copy of the current toolkit and `upstream-lock.json` before updating. Run the installer in verification mode (its default) to catch local customizations.
2. Select the new full commit SHA. Inspect the old-to-new diff in the upstream repository, including changes to paths, licenses, metadata, references and possible executable behavior. Resolve any moved paths within that same repository. Check the original description before repairing malformed YAML.
3. Generate a candidate in a fresh staging directory. This optional maintenance command uses PyYAML. Replace the three placeholders below with the reviewed skill name, path to its repository and full commit. For a moved path, update the source allowlist in a separate toolkit copy first. The command reads Git blobs, verifies the metadata, and creates a candidate lock and both variants. Check for additional references, changed dependencies and changes to license terms before applying it.

   ```sh
   uv run --with PyYAML==6.0.3 python packaging/propose_update.py SKILL CHECKOUT COMMIT /tmp/editorial-update
   ```

4. Compare the candidate with the installed directories and lock. Do a trial in a copy of the complete toolkit by replacing the affected directories and lock there, running its installer with a temporary home, and reproducing the proposed sources using `--rebuild`. Run the evaluation suite in the trial environment. Once satisfied, apply the reviewed directories and lock to the canonical toolkit and re-run the installer. Preserve user changes discovered by verification and keep the previous version for rollback. The manifest date records the day the bundle was prepared for installation.

The installer intentionally has no “latest” mode. Published manuscript reports should retain the versions actually used for their run.

## Source and dependency inspection (December 12, 2026)

- **Writing Beats** and **Writing Shape** use a fixed source pile. Both ask the user to select among candidate moves and expect immediate disk writes. Beautiful Prose chooses its exposition internally and edits only the candidate manuscript. The selected upstream directories contain only Markdown and static UI/policy YAML. The Matt Pocock MIT license accompanies each.
- **Style Editing** covers grammatical subjects, nominalizations, the end of a sentence, paragraph topic strings and old-to-new information flow. Its mention of `ai-writing-tropes` is an optional complement. No dependency or executable is required. The Agenta repository license places this path under MIT Expat. The local frontmatter repair quotes the existing description, including its punctuation. All prose after the frontmatter is unchanged.
- **Writing Clearly and Concisely** reads the 1918 Strunk reference during sentence editing. The full 71,024-byte Markdown reference accompanies the skill. The upstream package declares public-domain licensing and credits William Strunk Jr. and Project Gutenberg. An attribution note credits packaging by Jesse Vincent. The package also offers plugin adapters in several languages, none required for this installation. The suggestion to delegate a copyedit is optional; the independent scientific review has a separate role. Historical usage preferences yield to scientific precision, inclusive contemporary usage, venue rules and authorial voice.
- **Humanizer** version 4.0.0 distinguishes stock phrasing from deliberate parallelism, specific voice and genre conventions. Its source discussion and research links are citations, not runtime dependencies. The parent procedure preserves true contrasts, meaningful ranges, scientific hedges and technical repetition. Voice adjustments must come from the manuscript or the supplied author sample. The upstream repository ships packaging scripts and plugin manifests; this installation uses only the skill prose, optional Codex UI metadata and Siqi Chen’s MIT license.
- **Beautiful Prose** is the original orchestration skill. Its runner calls the selected model backend and local build tools as described in its integration guide. The five upstream skills install no commands, hooks, scheduled jobs or executable files.

[Codex invocation policy](https://developers.openai.com/codex/skills) · [Claude Code skill discovery and explicit invocation](https://code.claude.com/docs/en/skills)
