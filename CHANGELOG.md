# Changelog

All notable changes to the Conductor Skills plugin are documented here. Versions
correspond to the shared `VERSION` file (see [PUBLISHING.md](PUBLISHING.md) for
what that means across the five distribution channels).

## Unreleased

## 1.9.1

### Added

- Pi package: `pi install npm:@conductor-oss/conductor-skills` installs the
  skill and the five `/conductor*` commands in [Pi](https://pi.dev/). The
  `pi-package` keyword makes the npm package eligible for the
  [Pi package gallery](https://pi.dev/packages).

### Changed

- `conductor_api.py get-execution` now leaves out tasks unless
  `--include-tasks` is passed. Before, the flag had no effect and tasks were
  always returned.

### Fixed

- `conductor_api.py search-workflows` now applies `--status` when `--query` is
  also given.

## 1.9.0

### Added

- OpenAI plugin directory channel: a skills-only, desktop-only plugin for the
  ChatGPT desktop app and Codex.
- `scripts/build_openai_plugin.py` builds the submission ZIP
  (`dist/conductor-openai-plugin-<VERSION>.zip`) with the same bytes on every
  build.
- `Release OpenAI Plugin` workflow: a `vX.Y.Z` tag validates, builds the ZIP,
  and attaches it to a GitHub Release. The portal upload stays manual.
- `scripts/validate_plugin.py` checks root `plugin.json` and every skill
  against the OpenAI plugin directory limits.

### Changed

- OpenAI listing fields moved into root `plugin.json` under
  `extensions.com.openai`, the path OpenAI reads.

### Removed

- `.openai/plugin.json`.

## Unreleased

### Added

- ChatGPT/Codex plugin directory listing in the root `plugin.json`
  (`extensions.com.openai`): Developer Tools category, real Orkes privacy and
  terms links, square 512 px logo, and three default prompts.
- `scripts/build-openai-plugin.sh` builds the dashboard upload ZIP, converting
  each slash command into a `source-command-<name>` skill (the names the live
  v1.6.6 listing already uses), and `validate_plugin.py` checks the listing
  against the directory rules.

### Removed

- `.openai/plugin.json`, which OpenAI never read and which had placeholder
  `example.com` links.

## 1.8.0

### Added

- End-to-end Conductor Agent guidance for Python, TypeScript, Java, and C#,
  including native agents, supported third-party SDK bridges, remote A2A and
  hosted agents, tools, guardrails, memory, HITL, testing, deployment, serving,
  scheduling, observation, and workflow `AGENT` tasks.
- `/conductor-scaffold-agent`, agent-focused workflow examples, framework
  bridge samples, fallback REST operations, and 40 new agent evaluation cases.
- Deployable software-society and 120-specialist Bengaluru writers' room
  examples. Both use bounded tools and deterministic workflow-owned approval;
  the writers' room isolates phase executions to stay below payload limits.

### Fixed

- Installer verification now tests the native shared skill directories used by
  Codex, Gemini, Cursor, OpenCode, Copilot, Amp, Cline, and Windsurf.
- Task-definition commands now match the current CLI (`conductor task ...`).
- Eval report merging rejects missing shards, missing results, and duplicates.
- Generated SQLite, Python bytecode, coverage, and pytest artifacts are ignored
  and excluded from published packages.

### Changed

- All published manifests and installers are versioned consistently at 1.8.0.
- Plugin CI now runs the 428-check installer/package matrix and all offline
  Python agent example tests in addition to manifest validation.
- Vercel AI examples pin the compatible AI SDK 4 tool shape and document the
  native adapter required for AI SDK 5+.
- First-time setup now creates `developer` and `localhost` profiles, defaults
  skill operations to Developer Edition, and keeps access-key creation and
  one-time secret entry under direct user control.

## 1.7.0

### Added

- Native skill-directory installs: Codex, Gemini, Cursor, and OpenCode now get
  an intact copy of the skill directory at `~/.agents/skills/conductor/`
  (global) or `.agents/skills/conductor/` (project), instead of a single
  assembled markdown file. Cline and Windsurf projects got the same treatment.
  The shared directory is physically written once per run and reused by every
  agent that points at it.
- GitHub Copilot and Amp are now real participants in that shared install
  rather than a hardcoded no-op: installing either one for the first time
  writes the shared directory itself if nothing else has yet, and both get
  their own manifest entry, upgrade path, and refcounted uninstall — the same
  as Codex/Gemini/Cursor/OpenCode. Previously, running the installer for
  copilot or amp alone (with no other shared-dir agent already installed)
  printed a misleading "already covered" message without actually installing
  anything.
- `.openai/plugin.json` for the OpenAI Apps SDK plugin manifest.
- Install summary output is now grouped by physical install location (one
  line per directory, listing every agent that shares it) instead of one line
  per agent.

### Fixed

- `--all --uninstall` now also removes agents whose manifest entry is still
  present but whose CLI/config the installer can no longer detect (e.g. the
  tool itself was uninstalled outside this script) — previously those agents'
  files were silently orphaned because `--all` only looked at what it could
  currently detect.
- `--global --uninstall` for an agent that doesn't support a global install
  (e.g. Amazon Q) now errors explicitly instead of silently doing nothing.
- Reinstalling/upgrading an agent whose files previously lived at a different
  path (e.g. a pre-1.6.6 single-file install) now prints a one-time warning
  naming the old path so it can be cleaned up by hand. The installer never
  auto-deletes it — we can't tell whether the user has since edited that file.
- `--check` now resolves the manifest path the same way install/uninstall do,
  so check-mode output can't disagree with what a real run would do.

### Changed

- `scripts/validate_plugin.py` (the CI version-consistency check) now also
  checks the four files it previously missed: root `plugin.json`,
  `.cursor-plugin/plugin.json`, `.cursor-plugin/marketplace.json`, and
  `.openai/plugin.json` — nine files plus `VERSION` in total, up from six.
  `PUBLISHING.md`'s release checklist and "what CI validates" section were
  updated to match.
- `README.md` and `TESTING.md` updated to describe Copilot/Amp as real
  shared-directory participants rather than passive no-ops.

### Considered, not changed

- A separate review flagged that the manifest (`~/.conductor-skills/manifest.json`,
  or `$project_dir/.conductor-skills/manifest.json`) lives inside Aider's own
  install directory, and Aider's uninstall does `rm -rf` on that directory —
  so uninstalling Aider alone, after installing it alongside other agents,
  deletes everyone else's manifest entries too. This requires installing
  Aider plus at least one other agent into the same manifest and then
  uninstalling only Aider, which is a real but narrow path. Given the low
  likelihood versus the risk of moving where the manifest lives, this was
  deliberately left unfixed in this release.
