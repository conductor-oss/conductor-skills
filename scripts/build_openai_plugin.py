#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
ICON_KEYS = ("composerIcon", "composerIconDark", "logo", "logoDark")
SKIPPED_DIRS = {"__pycache__", ".pytest_cache"}
MAX_ZIP_BYTES = 100 * 1024 * 1024
MAX_ENTRIES = 5000
MAX_PATH_SEGMENTS = 20


def is_shipped(rel: str) -> bool:
    path = PurePosixPath(rel)
    if SKIPPED_DIRS.intersection(path.parts[:-1]):
        return False
    return path.suffix != ".pyc"


def plugin_files(root: Path) -> list[str]:
    manifest = json.loads((root / "plugin.json").read_text())
    interface = manifest.get("extensions", {}).get("com.openai", {}).get("interface", {})
    files = {"plugin.json", "LICENSE.txt"}
    for key in ICON_KEYS:
        if key in interface:
            files.add(PurePosixPath(interface[key]).as_posix())
    tracked = subprocess.run(
        ["git", "ls-files", "-z", "skills/", "commands/"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    files.update(rel for rel in tracked.split("\0") if rel and is_shipped(rel))
    return sorted(files)


def command_skill(name: str, text: str) -> str:
    """Turn commands/<name>.md into the source-command-<name> skill.

    OpenAI plugins have no slash commands. The live listing (v1.6.6) exposed
    them as source-command-<name> skills, so keep those names for users.
    """
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"commands/{name}.md has no frontmatter")
    out = [lines[0], f"name: source-command-{name}\n"]
    closed = False
    for line in lines[1:]:
        if not closed and line.strip() == "---":
            closed = True
        elif not closed and line.startswith("name:"):
            continue
        out.append(line)
    # The file moves from commands/ to skills/<skill>/, one level deeper.
    return "".join(out).replace("](../skills/", "](../")


def zip_entries(root: Path) -> list[tuple[str, bytes]]:
    entries = []
    for rel in plugin_files(root):
        path = PurePosixPath(rel)
        if path.parts[0] == "commands" and path.suffix == ".md" and len(path.parts) == 2:
            text = (root / rel).read_text()
            entries.append(
                (f"skills/source-command-{path.stem}/SKILL.md", command_skill(path.stem, text).encode())
            )
        else:
            entries.append((rel, (root / rel).read_bytes()))
    return sorted(entries)


def build_zip(root: Path, out_dir: Path) -> Path:
    version = (root / "VERSION").read_text().strip()
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"conductor-openai-plugin-{version}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_STORED) as archive:
        for name, data in zip_entries(root):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    return zip_path


def zip_errors(zip_path: Path) -> list[str]:
    found: list[str] = []
    size = zip_path.stat().st_size
    if size > MAX_ZIP_BYTES:
        found.append(f"ZIP is {size} bytes, limit {MAX_ZIP_BYTES}")
    with zipfile.ZipFile(zip_path) as archive:
        entries = archive.namelist()
    if len(entries) > MAX_ENTRIES:
        found.append(f"ZIP has {len(entries)} entries, limit {MAX_ENTRIES}")
    if "plugin.json" not in entries:
        found.append("ZIP has no plugin.json at its root")
    for entry in entries:
        parts = entry.split("/")
        if entry.startswith("/"):
            found.append(f"ZIP entry is an absolute path: {entry}")
        elif "\\" in entry:
            found.append(f"ZIP entry has a backslash: {entry}")
        elif ".." in parts:
            found.append(f"ZIP entry has '..': {entry}")
        elif len(parts) > MAX_PATH_SEGMENTS:
            found.append(f"ZIP entry has more than {MAX_PATH_SEGMENTS} path segments: {entry}")
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the OpenAI plugin submission ZIP.")
    parser.add_argument("--out", default="dist", help="output directory, relative to the repo root")
    args = parser.parse_args(argv)
    zip_path = build_zip(ROOT, ROOT / args.out)
    found = zip_errors(zip_path)
    for message in found:
        print(f"error: {message}", file=sys.stderr)
    if found:
        return 1
    with zipfile.ZipFile(zip_path) as archive:
        count = len(archive.namelist())
    print(f"{zip_path}: {count} entries, {zip_path.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
