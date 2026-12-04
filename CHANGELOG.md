# Changelog

All notable changes to the Conductor Skills plugin are documented here. Versions
correspond to the shared `VERSION` file (see [PUBLISHING.md](PUBLISHING.md) for
what that means across the three distribution channels).

## 2.0.0

Setup changed: how the agent picks a server and connects. Existing profiles,
CLIs and `CONDUCTOR_*` environment variables keep working.

### Changed

- **Server, then flavor, then connect.** The agent picks the server in a fixed
  order: a URL or "Developer Edition" in the request, `CONDUCTOR_SERVER_URL`, a
  single working profile, a working `developer` profile among several (it says
  so; otherwise it asks), a running local server, and only then Developer
  Edition (announced). It probes OSS vs Orkes **before** connecting: OSS needs
  no auth; Orkes reuses a working profile or injected `CONDUCTOR_AUTH_*`.
- **Connecting to an Orkes server** uses `conductor create-app` on any Orkes
  cluster, localhost included: the user signs in and clicks Approve on the
  cluster's approval page, and no key or secret is typed or pasted. The skill
  never judges from the URL whether it will work; the CLI decides. A cluster
  without the page stops with `no_approval_page` (older CLIs: `no_launchpad`),
  and the user creates an access key under Access Control → Applications and
  saves it with `conductor config save`. `oss_server` means no key is needed.
  The application gets `WORKER` plus `METADATA_MANAGER`, or `METADATA_API` where
  the server is configured that way; with `METADATA_API`, 403s on other people's
  workflows and on `conductor integration create -i` are expected and not retried.
- **A blocked `create-app`** (a permission or auto-mode check on it or on the
  `npx`/`conductor` call) is handed to the user as the exact command for
  `! <command>`; the skill waits for done and doesn't fall back to manual keys.
- **The CLI.** Resolution is unchanged (on PATH, else `npx --yes`, a global npm
  install only after asking, else the Python fallback); `npx` now passes
  `--yes`, never `sudo`, and an nvm/asdf hint comes before the fallback. A
  newer CLI is needed only for `create-app` and `conductor integration create -i`:
  the agent checks `<command> --help` right before running them and, if it's
  too old, asks and runs `conductor update`.
- **Missing LLM integrations on Orkes** are created by the user with
  `conductor integration create -i` in their own terminal (hidden key prompt), or in
  the UI.
- The skill description no longer promises local auto-detection; it says it
  works with OSS Conductor and Orkes Conductor.

### Added

- `conductor_api.py worker-env --profile <p> --out <dir>/.env [--overwrite]`:
  writes a saved profile's `CONDUCTOR_SERVER_URL`, `CONDUCTOR_AUTH_KEY` and
  `CONDUCTOR_AUTH_SECRET` into a worker's `.env` (atomic, 0600, other lines
  kept, `.gitignore` updated in a git repo) and prints only the names. On
  Orkes, the skill offers it (asking first) instead of having anyone copy the
  key and secret out of the profile YAML, and never reads the `.env` back.
- Evals: `"topics"` per eval, so the runner sends SKILL.md plus only the
  references and examples an eval needs (largest per-eval context about 210k
  chars, down from 338k). `validate_plugin.py` checks topics and budgets the
  largest per-eval context. The Connected Apps evals get a `connected-apps`
  topic.
- Evals for CI with injected credentials, existing `developer` + `localhost`
  profiles, a running local server, a Launch Pad prompt naming Developer
  Edition, `create-app failed (no_approval_page)`, a localhost Orkes server
  with no profile, a blocked `npx … create-app` call, and a CLI too old for
  `create-app`.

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
