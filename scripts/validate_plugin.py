#!/usr/bin/env python3
"""Validate the Claude Code plugin/marketplace manifest.

Checks:
  1. JSON syntax for plugin.json and marketplace.json.
  2. Required top-level fields present.
  3. Plugin version matches VERSION across every file that duplicates it:
     .claude-plugin/plugin.json, .claude-plugin/marketplace.json,
     package.json, install.sh, install.ps1, root plugin.json,
     .cursor-plugin/plugin.json, .cursor-plugin/marketplace.json.
  4. Each plugin's `source` path resolves and contains a SKILL.md.
  5. Frontmatter `name` in SKILL.md matches the plugin entry name.
  6. Installer parity: the SKILL_FILES lists in install.sh and install.ps1 ship
     every file under skills/conductor/** (no missing, no phantom entries).
  7. Every JSON under skills/*/examples/** parses; AGENT tasks inside
     examples/workflows/*.json follow the shipped AGENT contract.
  8. Eval schema for evaluations/*.json (warns when a cited optimization rule
     id has no heading in references/optimization.md).
  9. Eval context-size budget — the bytes run_evals.py puts in the system prompt.
  10. Amp's public installer contract: help, detection, shared paths, and
      shared install/uninstall handling on Unix and PowerShell.
  11. OpenAI plugin directory limits for root plugin.json and every skill.

Exits non-zero on any failure. No third-party dependencies.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_FILE = ROOT / ".claude-plugin" / "plugin.json"
MARKETPLACE_FILE = ROOT / ".claude-plugin" / "marketplace.json"
VERSION_FILE = ROOT / "VERSION"
SKILL_ROOT = ROOT / "skills" / "conductor"
INSTALL_SH = ROOT / "install.sh"
INSTALL_PS1 = ROOT / "install.ps1"
EVAL_DIR = ROOT / "evaluations"
OPTIMIZATION_MD = SKILL_ROOT / "references" / "optimization.md"

# Eval context budget (chars). run_evals.py sends SKILL.md + references/*.md +
# examples/*.md as one system prompt; keep it well inside every provider's window.
CONTEXT_WARN_CHARS = 300_000
CONTEXT_FAIL_CHARS = 340_000

# Shipped AGENT task contract (see references/workflow-definition.md).
VALID_AGENT_TYPES = {
    "conductor",
    "a2a",
    "microsoft-foundry",
    "azure-foundry",
    "openai-assistants",
    "bedrock",
}
AGENT_TARGET_KEYS = ("name", "agentUrl", "executionId", "agentConfig", "framework", "skillRef")

REQUIRED_EVAL_KEYS = ("name", "skills", "query", "expected_behavior", "success_criteria")
RULE_ID = re.compile(r"\b([A-F]\d{1,2})\b")
EMPHASIS = re.compile(r"`([^`]*)`|\*\*([^*]*)\*\*")

OPENAI_NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
OPENAI_BRAND_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")
OPENAI_SVG_VIEWBOX = re.compile(r"viewBox\s*=\s*[\"']([^\"']+)[\"']")
OPENAI_REQUIRED_TEXT = {
    "displayName": 30,
    "shortDescription": 30,
    "longDescription": 4000,
    "developerName": 80,
}
OPENAI_URL_KEYS = ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL")
OPENAI_ICON_KEYS = ("composerIcon", "composerIconDark", "logo", "logoDark")
OPENAI_COLOR_KEYS = ("brandColor", "brandColorDark")
OPENAI_NAME_SUFFIXES = ("mcp server", "mcp", "plugin")

errors: list[str] = []
warnings: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def load_json(path: Path) -> dict:
    if not path.exists():
        fail(f"missing: {path.relative_to(ROOT)}")
        return {}
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as e:
        fail(f"invalid JSON in {path.relative_to(ROOT)}: {e}")
        return {}


def require(obj: dict, key: str, where: str) -> None:
    if key not in obj:
        fail(f"{where} missing required field: {key!r}")


def read_frontmatter_field(skill_md: Path, field: str) -> str | None:
    if not skill_md.exists():
        return None
    text = skill_md.read_text()
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    for line in text[3:end].splitlines():
        line = line.strip()
        if line.startswith(f"{field}:"):
            return line.split(":", 1)[1].strip().strip('"').strip("'")
    return None


def read_skill_name(skill_md: Path) -> str | None:
    """Extract `name:` from YAML frontmatter."""
    return read_frontmatter_field(skill_md, "name")


def read_skill_description(skill_md: Path) -> str | None:
    return read_frontmatter_field(skill_md, "description")


# ---------------------------------------------------------------------------
# Installer parity
# ---------------------------------------------------------------------------

def parse_installer_list(path: Path, opener: str) -> list[str] | None:
    """Return the quoted entries of the SKILL_FILES array in an installer script."""
    if not path.exists():
        fail(f"missing: {path.relative_to(ROOT)}")
        return None
    m = re.search(re.escape(opener) + r"(.*?)\n\)", path.read_text(), re.S)
    if not m:
        fail(f"{path.name}: could not find the {opener!r} ... ) block")
        return None
    return re.findall(r'"([^"]+)"', m.group(1))


def check_installer_parity() -> None:
    shipped = {
        str(p.relative_to(ROOT))
        for p in SKILL_ROOT.rglob("*")
        if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts
    }
    lists = {
        "install.sh": parse_installer_list(INSTALL_SH, "SKILL_FILES=("),
        "install.ps1": parse_installer_list(INSTALL_PS1, "$SKILL_FILES = @("),
    }
    for script, entries in lists.items():
        if entries is None:
            continue
        listed = set(entries)
        for dupe in sorted({e for e in entries if entries.count(e) > 1}):
            fail(f"{script}: duplicate SKILL_FILES entry {dupe}")
        for missing in sorted(shipped - listed):
            fail(f"{script}: SKILL_FILES does not ship {missing}")
        for phantom in sorted(listed - shipped):
            fail(f"{script}: SKILL_FILES lists non-existent file {phantom}")
    sh, ps1 = lists["install.sh"], lists["install.ps1"]
    if sh is not None and ps1 is not None and set(sh) != set(ps1):
        fail(
            "install.sh and install.ps1 SKILL_FILES lists differ: "
            + ", ".join(sorted(set(sh) ^ set(ps1)))
        )

    # On case-insensitive filesystems, a broad ignore such as AGENTS.md can
    # silently hide a lowercase agents.md. Ensure every locally shipped file is
    # actually committed so a clean Linux checkout sees the same package.
    if (ROOT / ".git").exists():
        result = subprocess.run(
            ["git", "ls-files", "-z", "--", "skills/conductor"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        tracked = {path for path in result.stdout.split("\0") if path}
        for untracked in sorted(shipped - tracked):
            fail(f"installer skill file is not tracked by git: {untracked}")


# ---------------------------------------------------------------------------
# Example JSON + AGENT lint
# ---------------------------------------------------------------------------

def iter_tasks(tasks):
    """Yield every task in a workflow, descending into container task bodies."""
    for task in tasks or []:
        if not isinstance(task, dict):
            continue
        yield task
        for branch in task.get("forkTasks") or []:
            yield from iter_tasks(branch)
        for case in (task.get("decisionCases") or {}).values():
            yield from iter_tasks(case)
        yield from iter_tasks(task.get("defaultCase") or [])
        yield from iter_tasks(task.get("loopOver") or [])


def lint_workflow_example(rel: Path, data) -> None:
    tasks = data.get("tasks") if isinstance(data, dict) else None
    if not isinstance(tasks, list) or not tasks:
        fail(f"workflow example {rel}: 'tasks' must be a non-empty array")
        return
    has_agent_task = False
    for task in iter_tasks(tasks):
        ref = task.get("taskReferenceName") or task.get("name") or "<unnamed>"
        for key in ("name", "taskReferenceName", "type"):
            if not task.get(key):
                fail(f"workflow example {rel}: task {ref!r} missing {key!r}")
        if task.get("type") != "AGENT":
            continue
        has_agent_task = True
        params = task.get("inputParameters") or {}
        agent_type = params.get("agentType")
        if agent_type is not None and agent_type not in VALID_AGENT_TYPES:
            fail(
                f"workflow example {rel}: AGENT {ref!r} has invalid agentType {agent_type!r} "
                f"(valid: {', '.join(sorted(VALID_AGENT_TYPES))})"
            )
        if "agentName" in params:
            fail(f"workflow example {rel}: AGENT {ref!r} uses 'agentName' — the input field is 'name'")
        if not any(k in params for k in AGENT_TARGET_KEYS):
            fail(
                f"workflow example {rel}: AGENT {ref!r} needs one of "
                + "/".join(AGENT_TARGET_KEYS)
            )
        if agent_type == "conductor" and not params.get("prompt"):
            fail(f"workflow example {rel}: AGENT {ref!r} conductor mode requires 'prompt'")
        max_duration = params.get("maxDurationSeconds")
        if not isinstance(max_duration, int) or isinstance(max_duration, bool) or max_duration <= 0:
            fail(
                f"workflow example {rel}: AGENT {ref!r} needs a positive integer "
                "maxDurationSeconds (optimization rule F1)"
            )

    if has_agent_task:
        timeout = data.get("timeoutSeconds")
        if not isinstance(timeout, int) or isinstance(timeout, bool) or timeout <= 0:
            fail(
                f"workflow example {rel}: workflows containing AGENT tasks need a positive "
                "timeoutSeconds (optimization rules F1/B2)"
            )
        if data.get("timeoutPolicy") not in {"TIME_OUT_WF", "ALERT_ONLY"}:
            fail(
                f"workflow example {rel}: workflows containing AGENT tasks need timeoutPolicy "
                "TIME_OUT_WF or ALERT_ONLY (optimization rules F1/B2)"
            )


def check_example_json() -> None:
    for json_file in sorted(ROOT.glob("skills/*/examples/**/*.json")):
        rel = json_file.relative_to(ROOT)
        is_workflow = json_file.parent.name == "workflows"
        label = "workflow example" if is_workflow else "example"
        try:
            data = json.loads(json_file.read_text())
        except json.JSONDecodeError as e:
            fail(f"{label} {rel}: invalid JSON: {e}")
            continue
        if is_workflow:
            lint_workflow_example(rel, data)


def check_fallback_command_syntax() -> None:
    """Keep documented conductor_api.py calls aligned with its argparse contract."""
    files = [
        *sorted(SKILL_ROOT.rglob("*.md")),
        *sorted((ROOT / "commands").glob("*.md")),
        *sorted(EVAL_DIR.glob("*.json")),
        ROOT / "TESTING.md",
    ]
    command_patterns = {
        "agent-deploy-config": "--file",
        "agent-cancel": "--id",
    }
    prefix = r'(?:python3\s+["\']?\$CONDUCTOR_API["\']?\s+|conductor_api\.py\s+)'
    for path in files:
        if not path.exists():
            continue
        contents = path.read_text()
        for command, required_flag in command_patterns.items():
            pattern = re.compile(
                prefix + re.escape(command) + r"\s+(?!" + re.escape(required_flag) + r"\b)"
            )
            if pattern.search(contents):
                fail(
                    f"{path.relative_to(ROOT)}: documented {command} call must use "
                    f"{required_flag}"
                )


def check_remote_setup_contract() -> None:
    """Reject remote-setup instructions that expose secrets or use obsolete CLI syntax."""
    files = [
        SKILL_ROOT / "SKILL.md",
        *sorted((SKILL_ROOT / "references").glob("*.md")),
        *sorted((ROOT / "commands").glob("*.md")),
        *sorted(EVAL_DIR.glob("*.json")),
        ROOT / "TESTING.md",
    ]
    forbidden = {
        "conductor config save --server": (
            "config save is interactive; use `conductor config save --profile <name>`"
        ),
        "~/.conductor-cli/config.yaml": (
            "profiles use config-<profile>.yaml and raw credential files must not be read"
        ),
        "key/secret auth (token only)": (
            "the fallback supports Orkes key/secret exchange"
        ),
        "Auth: token only": (
            "the fallback supports Orkes key/secret exchange"
        ),
    }
    for path in files:
        if not path.exists():
            continue
        contents = path.read_text()
        for stale, correction in forbidden.items():
            if stale in contents:
                fail(f"{path.relative_to(ROOT)}: stale remote setup text {stale!r}; {correction}")

    setup = SKILL_ROOT / "references" / "setup.md"
    if setup.exists():
        contents = setup.read_text()
        for required in (
            "conductor config save --profile developer",
            "conductor config save --profile localhost",
            "conductor --profile developer workflow list --json",
            "Access Control → Applications",
        ):
            if required not in contents:
                fail(
                    f"{setup.relative_to(ROOT)}: default dual-profile setup missing "
                    f"{required!r}"
                )

    for installer in (ROOT / "install.sh", ROOT / "install.ps1"):
        if not installer.exists():
            continue
        contents = installer.read_text()
        for required in (
            "both my Conductor profiles: developer and localhost",
            "[default] developer",
        ):
            if required not in contents:
                fail(
                    f"{installer.relative_to(ROOT)}: first-install welcome missing "
                    f"{required!r}"
                )

    fallback = SKILL_ROOT / "scripts" / "conductor_api.py"
    if fallback.exists():
        contents = fallback.read_text()
        for required in ("normalize_server_url", "exchange_auth_token", '"/token"'):
            if required not in contents:
                fail(f"{fallback.relative_to(ROOT)}: remote auth support missing {required!r}")

    remote_eval = EVAL_DIR / "remote-orkes-auth.json"
    if not remote_eval.exists():
        fail("missing evaluations/remote-orkes-auth.json regression scenario")


# ---------------------------------------------------------------------------
# Amp installer contract
# ---------------------------------------------------------------------------

def check_amp_installer_contract() -> None:
    """Keep Amp on the shared Agent Skills installation path.

    Amp deliberately shares .agents/skills/conductor with the other native
    Agent Skills consumers. These focused checks cover every public installer
    surface so a future refactor cannot leave a partially supported `amp`
    identifier behind (for example, install works but uninstall leaks files).
    """
    files = {
        "install.sh": INSTALL_SH,
        "install.ps1": INSTALL_PS1,
        "bin/conductor-skills.js": ROOT / "bin" / "conductor-skills.js",
    }
    contents: dict[str, str] = {}
    for name, path in files.items():
        if not path.exists():
            fail(f"missing: {name}")
            continue
        contents[name] = path.read_text()

    def require_text(script: str, expected: str, contract: str) -> None:
        if expected not in contents.get(script, ""):
            fail(f"{script}: Amp {contract} is missing {expected!r}")

    # Public identifier and each installer's user-facing help.
    require_text("install.sh", "  amp         Amp", "Unix help entry")
    require_text(
        "install.sh",
        "claude|codex|gemini|cursor|windsurf|cline|aider|copilot|amazonq|opencode|roo|amp",
        "Unix public agent identifier",
    )
    require_text("install.ps1", "roo, amp", "PowerShell help entry")
    # Check the $VALID_AGENTS line itself: $GLOBAL_AGENTS also contains "amp".
    if not any(
        line.startswith("$VALID_AGENTS") and '"amp"' in line
        for line in contents.get("install.ps1", "").splitlines()
    ):
        fail("install.ps1: Amp PowerShell public agent identifier is missing from $VALID_AGENTS")
    require_text("bin/conductor-skills.js", "copilot, amazonq, opencode, roo, amp", "npm help entry")

    # Detection must work whether Amp is installed as a command or represented
    # by its user-profile configuration directory.
    require_text("install.sh", "command -v amp", "Unix executable detection")
    require_text("install.sh", '$HOME/.config/amp', "Unix config-directory detection")
    require_text("install.ps1", "Get-Command amp", "PowerShell executable detection")
    require_text("install.ps1", '.config\\amp', "PowerShell config-directory detection")

    # Amp uses the shared Agent Skills location in both scopes; it must not
    # gain a divergent, Amp-only copy of the conductor skill.
    sh_shared_paths = (
        'codex|gemini|cursor|opencode|copilot|amp) echo "$HOME/.agents/skills/conductor"',
        'codex|gemini|cursor|opencode|copilot|amp) echo "$project_dir/.agents/skills/conductor"',
    )
    for expected in sh_shared_paths:
        require_text("install.sh", expected, "shared-directory mapping")
    ps_shared_paths = (
        '{$_ -in @("codex","gemini","cursor","opencode","copilot","amp")} { return Join-Path $installDir ".agents\\skills\\conductor" }',
        '{$_ -in @("codex","gemini","cursor","opencode","copilot","amp")} { return Join-Path $ProjDir ".agents\\skills\\conductor" }',
    )
    for expected in ps_shared_paths:
        require_text("install.ps1", expected, "shared-directory mapping")

    # The shared install-once/refcount behavior needs Amp in both the install
    # and uninstall groups. The same groups include Cline because it uses a
    # skill directory too, while its target path remains agent-specific.
    # No closing delimiter, so other skill-directory agents (e.g. Bob) may
    # follow Amp in these groups.
    sh_refcount_group = "codex|gemini|cursor|opencode|cline|copilot|amp"
    if contents.get("install.sh", "").count(sh_refcount_group) < 2:
        fail("install.sh: Amp must be in both shared install and uninstall groups")
    # The literal starts with '$AgentName -in @', rather than '$(', so retain
    # an explicit count of the agent list to keep this check formatting-agnostic.
    ps_agent_list = '@("codex","gemini","cursor","opencode","cline","copilot","amp"'
    if contents.get("install.ps1", "").count(ps_agent_list) < 2:
        fail("install.ps1: Amp must be in both shared install and uninstall groups")


# ---------------------------------------------------------------------------
# Eval schema
# ---------------------------------------------------------------------------

def iter_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from iter_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_strings(v)


def known_rule_ids() -> set[str]:
    if not OPTIMIZATION_MD.exists():
        return set()
    return set(re.findall(r"\*\*([A-F]\d{1,2})\.", OPTIMIZATION_MD.read_text()))


def check_eval_schema() -> None:
    rules = known_rule_ids()
    for eval_file in sorted(EVAL_DIR.glob("*.json")):
        rel = eval_file.relative_to(ROOT)
        try:
            data = json.loads(eval_file.read_text())
        except json.JSONDecodeError as e:
            fail(f"eval {rel}: invalid JSON: {e}")
            continue
        if not isinstance(data, dict):
            fail(f"eval {rel}: top level must be an object")
            continue
        for key in REQUIRED_EVAL_KEYS:
            if key not in data:
                fail(f"eval {rel}: missing required key {key!r}")
        skills = data.get("skills")
        if not isinstance(skills, list) or "conductor" not in skills:
            fail(f"eval {rel}: 'skills' must be a list containing \"conductor\"")
        criteria = data.get("success_criteria")
        if (
            not isinstance(criteria, list)
            or not criteria
            or not all(isinstance(c, str) and c.strip() for c in criteria)
        ):
            fail(f"eval {rel}: 'success_criteria' must be a non-empty list of strings")

        # Rule ids cited in backticks or bold must exist in optimization.md.
        cited: set[str] = set()
        for text in iter_strings(data):
            for m in EMPHASIS.finditer(text):
                cited.update(RULE_ID.findall(m.group(1) or m.group(2) or ""))
        for rule in sorted(cited - rules):
            warn(f"eval {rel}: cites rule {rule} but optimization.md has no **{rule}.** heading")


# ---------------------------------------------------------------------------
# Eval context budget
# ---------------------------------------------------------------------------

def check_ci_shards() -> None:
    """Every evaluations/*.json must match exactly one shard of the CI matrix in
    .github/workflows/evals.yml (each shard is a space-separated list of glob
    prefixes expanded as evaluations/<prefix>*.json)."""
    import fnmatch
    import re

    wf = ROOT / ".github" / "workflows" / "evals.yml"
    if not wf.exists():
        warn("no .github/workflows/evals.yml — skipping shard check")
        return
    m = re.search(r"^\s*shard:\s*\[(.*?)\]\s*$", wf.read_text(), re.M)
    if not m:
        fail("evals.yml: could not find the `shard: [...]` matrix line")
        return
    shards = [x.strip().strip('"').strip("'") for x in m.group(1).split(",") if x.strip()]
    evals = sorted(p.name for p in (ROOT / "evaluations").glob("*.json"))
    for name in evals:
        hits = [sh for sh in shards if any(fnmatch.fnmatchcase(name, prefix + "*.json") for prefix in sh.split())]
        if not hits:
            fail(f"evaluations/{name} matches no CI shard in evals.yml ({shards})")
        elif len(hits) > 1:
            fail(f"evaluations/{name} matches {len(hits)} CI shards: {hits}")


# ---------------------------------------------------------------------------
# OpenAI plugin directory listing
# ---------------------------------------------------------------------------

OPENAI_REQUIRED = ("displayName", "shortDescription", "longDescription", "developerName", "category")
OPENAI_URLS = ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL")
OPENAI_LIMITS = {"displayName": 30, "shortDescription": 30, "longDescription": 4000, "developerName": 80}


def _image_size(path: Path) -> tuple[float, float] | None:
    """(width, height) of a PNG (IHDR) or SVG (width/height or viewBox); None if unknown."""
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if path.suffix.lower() == ".svg":
        text = data.decode("utf-8", "replace")
        m = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)\s*"', text)
        if m:
            return float(m.group(1)), float(m.group(2))
    return None


def _frontmatter_value(path: Path, key: str) -> str | None:
    """Single-line `key:` value from YAML frontmatter, quotes stripped."""
    text = path.read_text()
    end = text.find("\n---", 3)
    if not text.startswith("---") or end == -1:
        return None
    for line in text[3:end].splitlines():
        if line.startswith(f"{key}:"):
            return line.split(":", 1)[1].strip().strip('"').strip("'")
    return None


def check_openai_listing() -> None:
    """Root plugin.json carries the ChatGPT/Codex directory listing under
    extensions.com.openai. Catch what the submission dashboard would reject."""
    path = ROOT / "plugin.json"
    if not path.exists():
        return
    try:
        manifest = json.loads(path.read_text())
    except json.JSONDecodeError:
        return  # reported by the version check
    name = manifest.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        fail(f"plugin.json: name {name!r} must be <=64 lowercase letters/digits/single hyphens")
    extensions = manifest.get("extensions")
    openai = extensions.get("com.openai") if isinstance(extensions, dict) else None
    if not isinstance(openai, dict):
        fail("plugin.json: missing extensions.com.openai (ChatGPT/Codex directory listing)")
        return
    ui = openai.get("interface")
    where = "plugin.json extensions.com.openai.interface"
    if not isinstance(ui, dict):
        fail(f"{where}: must be an object")
        return

    def text(key: str) -> str:
        value = ui.get(key, "")
        if not isinstance(value, str):
            fail(f"{where}: {key} must be a string, got {value!r}")
            return ""
        return value

    for key in OPENAI_REQUIRED:
        if not text(key):
            fail(f"{where}: missing {key!r}")
    for key, limit in OPENAI_LIMITS.items():
        if len(text(key)) > limit:
            fail(f"{where}: {key} is {len(ui[key])} chars (max {limit})")
    for key in OPENAI_URLS:
        url = text(key)
        if not url.startswith("https://") or "example.com" in url:
            fail(f"{where}: {key} must be a real HTTPS URL, got {url!r}")
    prompts = ui.get("defaultPrompt", [])
    if (
        not isinstance(prompts, list)
        or len(prompts) > 3
        or any(not isinstance(p, str) or len(p) > 128 for p in prompts)
    ):
        fail(f"{where}: defaultPrompt must be a list of at most 3 strings of <=128 chars")
    for key in ("brandColor", "brandColorDark"):
        if key in ui and not re.fullmatch(r"#[0-9A-Fa-f]{6}", text(key)):
            fail(f"{where}: {key} must be #RRGGBB")
    for key in ("logo", "logoDark", "composerIcon", "composerIconDark"):
        if key not in ui:
            continue
        rel = text(key)
        asset = (ROOT / rel).resolve()
        # The upload ZIP only packages git-tracked files under assets/
        # (scripts/build-openai-plugin.sh), so the reference must land there.
        if (
            not rel.startswith("./")
            or not asset.is_relative_to((ROOT / "assets").resolve())
            or not asset.is_file()
        ):
            fail(f"{where}: {key} {rel!r} must be an existing file under ./assets/")
            continue
        if (ROOT / ".git").exists() and subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "--error-unmatch", str(asset)],
            capture_output=True,
        ).returncode:
            fail(f"{where}: {key} {rel!r} is not tracked by git, so the build would omit it")
        if asset.stat().st_size > 5 * 1024 * 1024:
            fail(f"{where}: {key} {rel!r} exceeds 5 MiB")
        size = _image_size(asset)
        if size is None:
            warn(f"{where}: could not read dimensions of {rel!r}")
        elif size[0] != size[1] or size[0] < 48:
            fail(f"{where}: {key} {rel!r} must be square and >=48px, got {size[0]:g}x{size[1]:g}")

    # Agent Skills limits for every skill in the ZIP — commands ship as
    # source-command-<name> skills (scripts/build-openai-plugin.sh).
    skills = [(p, p.parent.name) for p in sorted(ROOT.glob("skills/*/SKILL.md"))]
    skills += [(p, f"source-command-{p.stem}") for p in sorted((ROOT / "commands").glob("*.md"))]
    for skill_md, skill_name in skills:
        rel = skill_md.relative_to(ROOT)
        if len(skill_name) > 64 or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", skill_name):
            fail(f"{rel}: skill name {skill_name!r} must be <=64 lowercase letters/digits/single hyphens")
        description = _frontmatter_value(skill_md, "description") or ""
        if not 1 <= len(description) <= 1024:
            fail(f"{rel}: description is {len(description)} chars (Agent Skills allows 1-1024)")


def eval_context_size() -> int:
    """Size of the skill context run_evals.py sends as the agent's system prompt.

    Prefers the real loader so the two never drift; falls back to the same
    globs (SKILL.md + references/*.md + examples/*.md) if the import fails.
    """
    try:
        sys.dont_write_bytecode = True  # do not litter scripts/__pycache__ in the repo
        sys.path.insert(0, str(ROOT / "scripts"))
        import run_evals  # noqa: WPS433 — local module, stdlib only

        return len(run_evals.load_skill_context())
    except Exception:
        files = [
            SKILL_ROOT / "SKILL.md",
            *sorted((SKILL_ROOT / "references").glob("*.md")),
            *sorted((SKILL_ROOT / "examples").glob("*.md")),
        ]
        return sum(len(f.read_text()) for f in files if f.exists())


def openai_url_error(key: str, value) -> str | None:
    if not isinstance(value, str) or len(value) > 1024:
        return f"plugin.json interface.{key} must be a URL of 1024 characters or fewer"
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.hostname:
        return f"plugin.json interface.{key} must be an https URL"
    if parsed.hostname == "example.com" or parsed.hostname.endswith(".example.com"):
        return f"plugin.json interface.{key} is a placeholder URL"
    return None


def openai_icon_error(root: Path, key: str, value) -> str | None:
    if not isinstance(value, str) or not value.startswith("./"):
        return f"plugin.json interface.{key} must be a path that starts with './'"
    icon = root / value
    if not icon.is_file():
        return f"plugin.json interface.{key} points to a missing file: {value}"
    if icon.suffix.lower() != ".svg":
        return None
    match = OPENAI_SVG_VIEWBOX.search(icon.read_text())
    try:
        box = [float(part) for part in re.split(r"[\s,]+", match.group(1).strip())] if match else []
    except ValueError:
        box = []
    if len(box) != 4 or box[2] != box[3] or box[2] < 48:
        return f"plugin.json interface.{key} must be an SVG with a square viewBox of 48 or more: {value}"
    return None


def openai_interface_errors(root: Path, interface: dict) -> list[str]:
    found: list[str] = []
    for key, limit in OPENAI_REQUIRED_TEXT.items():
        value = interface.get(key)
        if not isinstance(value, str) or not value:
            found.append(f"plugin.json interface.{key} is required")
        elif len(value) > limit:
            found.append(f"plugin.json interface.{key} is {len(value)} characters, limit {limit}")
    if not interface.get("category"):
        found.append("plugin.json interface.category is required")

    display_name = str(interface.get("displayName", "")).lower()
    if any(display_name.endswith(suffix) for suffix in OPENAI_NAME_SUFFIXES):
        found.append("plugin.json interface.displayName must not end with 'Plugin', 'MCP' or 'MCP Server'")

    for key, max_items, max_chars in (("capabilities", 20, 120), ("defaultPrompt", 3, 128)):
        items = interface.get(key, [])
        if not isinstance(items, list) or len(items) > max_items:
            found.append(f"plugin.json interface.{key} must be a list of {max_items} items or fewer")
        elif any(not isinstance(item, str) or len(item) > max_chars for item in items):
            found.append(f"plugin.json interface.{key} items must be {max_chars} characters or fewer")

    for key in OPENAI_URL_KEYS:
        if key in interface:
            error = openai_url_error(key, interface[key])
            if error:
                found.append(error)

    for key in OPENAI_COLOR_KEYS:
        if key in interface:
            value = interface[key]
            if not isinstance(value, str) or not OPENAI_BRAND_COLOR.match(value):
                found.append(f"plugin.json interface.{key} must be '#RRGGBB'")
            elif value.lower() == "#10a37f":
                found.append(f"plugin.json interface.{key} is the OpenAI sample colour")

    for key in OPENAI_ICON_KEYS:
        if key in interface:
            error = openai_icon_error(root, key, interface[key])
            if error:
                found.append(error)
    return found


def openai_skill_errors(root: Path, plugin_name: str) -> list[str]:
    found: list[str] = []
    skills_dir = root / "skills"
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
    if not skill_dirs:
        found.append("skills/ must contain at least one skill directory")
    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        rel = skill_md.relative_to(root).as_posix()
        if skill_dir.name.startswith("."):
            found.append(f"skill directory must not start with '.': {skill_dir.name}")
            continue
        skill_name = read_skill_name(skill_md)
        if not skill_name:
            found.append(f"{rel} must exist and start with frontmatter that has 'name'")
            continue
        description = read_skill_description(skill_md)
        if not description:
            found.append(f"{rel} frontmatter has no description")
        elif len(description) > 1024:
            found.append(f"{rel} description is {len(description)} characters, limit 1024")
        identity = f"{plugin_name}:{skill_name}"
        if len(identity) > 64:
            found.append(f"skill identity {identity} is {len(identity)} characters, limit 64")
    return found


def openai_plugin_errors(root: Path) -> list[str]:
    manifest_path = root / "plugin.json"
    try:
        manifest = json.loads(manifest_path.read_text())
    except (OSError, json.JSONDecodeError) as e:
        return [f"plugin.json cannot be read: {e}"]

    found: list[str] = []
    name = manifest.get("name")
    if not isinstance(name, str) or len(name) > 64 or not OPENAI_NAME.match(name):
        found.append("plugin.json name must be 64 characters or fewer: lowercase letters, digits, single hyphens")
    keywords = manifest.get("keywords", [])
    if not isinstance(keywords, list) or len(keywords) > 25:
        found.append("plugin.json keywords must be a list of 25 items or fewer")
    if "apps" in manifest or (root / ".app.json").exists():
        found.append("apps and .app.json are not allowed in a public plugin")
    if "hooks" in manifest or (root / "hooks").exists():
        found.append("lifecycle hooks are not allowed in a public plugin")

    extension = (manifest.get("extensions") or {}).get("com.openai")
    if not isinstance(extension, dict):
        found.append("plugin.json has no extensions.com.openai object")
    else:
        if extension.get("requires_local_executor") is not True:
            found.append("plugin.json extensions.com.openai.requires_local_executor must be true")
        interface = extension.get("interface")
        if not isinstance(interface, dict):
            found.append("plugin.json has no extensions.com.openai.interface object")
        else:
            found.extend(openai_interface_errors(root, interface))

    found.extend(openai_skill_errors(root, str(name)))
    return found


def check_openai_plugin() -> None:
    for message in openai_plugin_errors(ROOT):
        fail(message)


def main() -> int:
    plugin = load_json(PLUGIN_FILE)
    marketplace = load_json(MARKETPLACE_FILE)

    if plugin:
        for k in ("name", "version", "description"):
            require(plugin, k, "plugin.json")

    if marketplace:
        for k in ("name", "plugins"):
            require(marketplace, k, "marketplace.json")
        if not isinstance(marketplace.get("plugins"), list) or not marketplace["plugins"]:
            fail("marketplace.json: 'plugins' must be a non-empty array")

    # Version coherence
    file_version = VERSION_FILE.read_text().strip() if VERSION_FILE.exists() else None
    if file_version is None:
        fail("missing VERSION file")
    plugin_version = plugin.get("version")
    if plugin_version and file_version and plugin_version != file_version:
        fail(f"version mismatch: plugin.json={plugin_version} VERSION={file_version}")
    for entry in marketplace.get("plugins", []) or []:
        v = entry.get("version")
        if v and file_version and v != file_version:
            fail(
                f"version mismatch: marketplace.json plugin {entry.get('name')!r}={v} VERSION={file_version}"
            )

    # package.json version (npm distribution)
    pkg_json_path = ROOT / "package.json"
    if pkg_json_path.exists():
        try:
            pkg_json = json.loads(pkg_json_path.read_text())
            npm_version = pkg_json.get("version")
            if npm_version and file_version and npm_version != file_version:
                fail(f"version mismatch: package.json={npm_version} VERSION={file_version}")
        except json.JSONDecodeError as e:
            fail(f"invalid JSON in package.json: {e}")

    # Other per-agent plugin/marketplace manifests that duplicate the version.
    for rel_path in (
        "plugin.json",
        ".cursor-plugin/plugin.json",
    ):
        path = ROOT / rel_path
        if not path.exists():
            continue
        try:
            data = json.loads(path.read_text())
        except json.JSONDecodeError as e:
            fail(f"invalid JSON in {rel_path}: {e}")
            continue
        v = data.get("version")
        if v and file_version and v != file_version:
            fail(f"version mismatch: {rel_path}={v} VERSION={file_version}")

    cursor_marketplace_path = ROOT / ".cursor-plugin" / "marketplace.json"
    if cursor_marketplace_path.exists():
        try:
            cursor_marketplace = json.loads(cursor_marketplace_path.read_text())
        except json.JSONDecodeError as e:
            fail(f"invalid JSON in .cursor-plugin/marketplace.json: {e}")
        else:
            meta_version = cursor_marketplace.get("metadata", {}).get("version")
            if meta_version and file_version and meta_version != file_version:
                fail(
                    f"version mismatch: .cursor-plugin/marketplace.json metadata.version="
                    f"{meta_version} VERSION={file_version}"
                )
            for entry in cursor_marketplace.get("plugins", []) or []:
                v = entry.get("version")
                if v and file_version and v != file_version:
                    fail(
                        f"version mismatch: .cursor-plugin/marketplace.json plugin "
                        f"{entry.get('name')!r}={v} VERSION={file_version}"
                    )

    # install.sh / install.ps1 VERSION constants
    for script_name, pattern in (
        ("install.sh", r'VERSION="([^"]+)"'),
        ("install.ps1", r'\$SCRIPT_VERSION = "([^"]+)"'),
    ):
        script = ROOT / script_name
        if script.exists():
            m = re.search(pattern, script.read_text())
            if m and file_version and m.group(1) != file_version:
                fail(f"version mismatch: {script_name}={m.group(1)} VERSION={file_version}")

    # Source path + SKILL.md per marketplace entry
    for entry in marketplace.get("plugins", []) or []:
        name = entry.get("name")
        source = entry.get("source", "")
        if not name:
            fail("marketplace.json: a plugin entry has no 'name'")
            continue

        # `source` is relative to the marketplace root. "./" means the repo itself.
        source_dir = (ROOT / source).resolve() if source else ROOT
        if not source_dir.exists() or not source_dir.is_dir():
            fail(f"plugin {name!r}: source {source!r} does not resolve to a directory")
            continue

        # Find the matching SKILL.md. Try the conventional location first
        # (`skills/<name>/SKILL.md`); if not present, walk the source dir for
        # any SKILL.md whose frontmatter `name:` matches. This keeps the
        # validator working when future plugins use a different layout.
        skill_md = source_dir / "skills" / name / "SKILL.md"
        if not skill_md.exists():
            skill_md = None
            # Skip noisy / unrelated subtrees.
            for candidate in source_dir.rglob("SKILL.md"):
                rel = candidate.relative_to(source_dir).parts
                if rel and rel[0] in {".git", "node_modules", ".github", "evaluations"}:
                    continue
                if read_skill_name(candidate) == name:
                    skill_md = candidate
                    break
            if skill_md is None:
                fail(
                    f"plugin {name!r}: no SKILL.md found under {source_dir.relative_to(ROOT)} "
                    f"with frontmatter name={name!r}"
                )
                continue

        skill_name = read_skill_name(skill_md)
        if skill_name is None:
            fail(f"plugin {name!r}: SKILL.md has no 'name:' frontmatter")
        elif skill_name != name:
            fail(
                f"plugin {name!r}: SKILL.md frontmatter name={skill_name!r} does not match marketplace entry"
            )

    # Slash commands — every .md under commands/ must have frontmatter with description
    commands_dir = ROOT / "commands"
    if commands_dir.is_dir():
        for cmd_file in sorted(commands_dir.rglob("*.md")):
            text = cmd_file.read_text()
            rel = cmd_file.relative_to(ROOT)
            if not text.startswith("---"):
                fail(f"command {rel}: missing YAML frontmatter")
                continue
            end = text.find("\n---", 3)
            if end == -1:
                fail(f"command {rel}: malformed frontmatter (no closing ---)")
                continue
            fm = text[3:end]
            if not any(line.strip().startswith("description:") for line in fm.splitlines()):
                fail(f"command {rel}: frontmatter missing 'description:'")

    # Installer parity — every shipped skill file is in both installer lists.
    check_installer_parity()

    # Example JSON — every file under skills/*/examples/** must parse; AGENT lint for workflows.
    check_example_json()

    # Fallback command examples must match conductor_api.py's required flags.
    check_fallback_command_syntax()

    # Remote setup docs must match the current CLI and fallback auth contract.
    check_remote_setup_contract()

    # Amp must remain a complete native Agent Skills installer target.
    check_amp_installer_contract()
    check_openai_plugin()

    # Eval schema — every evaluations/*.json has the keys run_evals.py relies on.
    check_eval_schema()

    # CI shards — every eval file lands in exactly one shard of the evals.yml matrix.
    check_ci_shards()

    # OpenAI plugin directory listing in root plugin.json.
    check_openai_listing()

    # Eval context budget.
    size = eval_context_size()
    print(f"Eval context size: {size} chars (~{size // 4} tokens)")
    if size > CONTEXT_FAIL_CHARS:
        fail(f"eval context size {size} chars exceeds hard budget {CONTEXT_FAIL_CHARS}")
    elif size > CONTEXT_WARN_CHARS:
        warn(f"eval context size {size} chars exceeds soft budget {CONTEXT_WARN_CHARS}")

    if warnings:
        print("Plugin validation warnings:", file=sys.stderr)
        for w in warnings:
            print(f"  - {w}", file=sys.stderr)

    if errors:
        print("Plugin validation failed:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"Plugin validation OK (version {file_version})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
