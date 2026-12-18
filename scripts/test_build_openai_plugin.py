from __future__ import annotations

import json
import subprocess
import zipfile
from pathlib import Path

import pytest

from build_openai_plugin import build_zip, main, plugin_files, zip_errors

FILES = {
    "VERSION": "1.2.3\n",
    "LICENSE.txt": "Apache License\n",
    "assets/icon.svg": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"></svg>',
    "skills/conductor/SKILL.md": "---\nname: conductor\ndescription: Run workflows.\n---\n",
    "skills/conductor/scripts/conductor_api.py": "print('api')\n",
    "skills/conductor/scripts/test_conductor_api.py": "def test_api(): pass\n",
    "skills/conductor/examples/x/tests/test_x.py": "def test_x(): pass\n",
    "skills/conductor/examples/x/__pycache__/x.pyc": "bytes",
    "commands/conductor.md": "---\ndescription: menu\n---\n",
    ".claude-plugin/plugin.json": "{}",
}

SHIPPED = [
    "LICENSE.txt",
    "assets/icon.svg",
    "commands/conductor.md",
    "plugin.json",
    "skills/conductor/SKILL.md",
    "skills/conductor/examples/x/tests/test_x.py",
    "skills/conductor/scripts/conductor_api.py",
    "skills/conductor/scripts/test_conductor_api.py",
]


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    manifest = {
        "name": "conductor",
        "version": "1.2.3",
        "extensions": {
            "com.openai": {
                "interface": {"composerIcon": "./assets/icon.svg", "logo": "./assets/icon.svg"}
            }
        },
    }
    for rel, text in {**FILES, "plugin.json": json.dumps(manifest)}.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "-A", "-f"], cwd=root, check=True)
    return root


def names(zip_path: Path) -> list[str]:
    with zipfile.ZipFile(zip_path) as archive:
        return archive.namelist()


def test_zip_name_uses_version(repo, tmp_path):
    assert build_zip(repo, tmp_path / "out").name == "conductor-openai-plugin-1.2.3.zip"


def test_manifest_at_zip_root(repo, tmp_path):
    assert "plugin.json" in names(build_zip(repo, tmp_path / "out"))


def test_ships_skill_logo_licence(repo, tmp_path):
    assert names(build_zip(repo, tmp_path / "out")) == SHIPPED


def test_plugin_files_are_sorted(repo):
    assert plugin_files(repo) == SHIPPED


def test_bytecode_is_left_out(repo, tmp_path):
    for name in names(build_zip(repo, tmp_path / "out")):
        assert "__pycache__" not in name and not name.endswith(".pyc")


def test_every_tracked_skill_file_is_shipped(repo, tmp_path):
    shipped = names(build_zip(repo, tmp_path / "out"))
    assert "skills/conductor/examples/x/tests/test_x.py" in shipped
    assert "skills/conductor/scripts/test_conductor_api.py" in shipped


def test_other_agent_files_are_left_out(repo, tmp_path):
    for name in names(build_zip(repo, tmp_path / "out")):
        assert not name.startswith(".claude-plugin/")


def test_untracked_file_is_left_out(repo, tmp_path):
    (repo / "skills" / "conductor" / "notes.md").write_text("local notes\n")
    assert "skills/conductor/notes.md" not in names(build_zip(repo, tmp_path / "out"))


def test_same_bytes_on_two_builds(repo, tmp_path):
    first = build_zip(repo, tmp_path / "one").read_bytes()
    second = build_zip(repo, tmp_path / "two").read_bytes()
    assert first == second


def test_entries_have_fixed_time_and_mode(repo, tmp_path):
    with zipfile.ZipFile(build_zip(repo, tmp_path / "out")) as archive:
        for info in archive.infolist():
            assert info.date_time == (1980, 1, 1, 0, 0, 0)
            assert (info.external_attr >> 16) & 0o777 == 0o644


def test_missing_icon_stops_the_build(repo, tmp_path):
    (repo / "assets" / "icon.svg").unlink()
    with pytest.raises(FileNotFoundError):
        build_zip(repo, tmp_path / "out")


def test_zip_errors_clean(repo, tmp_path):
    assert zip_errors(build_zip(repo, tmp_path / "out")) == []


def test_zip_errors_missing_manifest(tmp_path):
    bad = tmp_path / "bad.zip"
    with zipfile.ZipFile(bad, "w") as archive:
        archive.writestr("skills/conductor/SKILL.md", "x")
    found = zip_errors(bad)
    assert len(found) == 1 and "plugin.json" in found[0]


@pytest.mark.parametrize("entry", ["../x", "/abs/x", "a\\b", "/".join(["d"] * 21)])
def test_zip_errors_bad_path(tmp_path, entry):
    bad = tmp_path / "bad.zip"
    with zipfile.ZipFile(bad, "w") as archive:
        archive.writestr("plugin.json", "{}")
        archive.writestr(zipfile.ZipInfo(entry), "x")
    found = zip_errors(bad)
    assert len(found) == 1 and entry in found[0]


def test_zip_errors_too_many_entries(tmp_path):
    bad = tmp_path / "bad.zip"
    with zipfile.ZipFile(bad, "w") as archive:
        archive.writestr("plugin.json", "{}")
        for index in range(5000):
            archive.writestr(f"f{index}", "")
    found = zip_errors(bad)
    assert len(found) == 1 and "5000" in found[0]


def test_main_writes_into_out(repo, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("build_openai_plugin.ROOT", repo)
    out = tmp_path / "dist"
    assert main(["--out", str(out)]) == 0
    assert (out / "conductor-openai-plugin-1.2.3.zip").is_file()
    assert "8 entries" in capsys.readouterr().out
