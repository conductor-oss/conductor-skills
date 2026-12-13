from __future__ import annotations

import json
from pathlib import Path

import pytest

import validate_plugin
from validate_plugin import openai_plugin_errors

SQUARE_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"></svg>'


def write_skill(root: Path, folder: str = "conductor", description: str = "Run workflows.") -> None:
    skill_dir = root / "skills" / folder
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(
        f'---\nname: {folder}\ndescription: "{description}"\n---\n\n# Skill\n'
    )


def make_plugin(tmp_path: Path, top: dict | None = None, openai: dict | None = None, **overrides) -> Path:
    interface = {
        "displayName": "Conductor OSS",
        "shortDescription": "Run Conductor workflows",
        "longDescription": "Create and run Conductor workflows.",
        "developerName": "Orkes Inc",
        "category": "Developer Tools",
        "capabilities": ["Create and run workflows"],
        "websiteURL": "https://conductor-oss.org/",
        "defaultPrompt": ["Set up Conductor."],
        "brandColor": "#1976D2",
        "composerIcon": "./assets/icon.svg",
        "logo": "./assets/icon.svg",
    }
    for key, value in overrides.items():
        if value is None:
            interface.pop(key, None)
        else:
            interface[key] = value
    extension = {"requires_local_executor": True, "interface": interface}
    extension.update(openai or {})
    manifest = {
        "name": "conductor",
        "version": "1.2.3",
        "description": "Conductor workflows",
        "keywords": ["conductor"],
        "extensions": {"com.openai": extension},
    }
    manifest.update(top or {})
    (tmp_path / "plugin.json").write_text(json.dumps(manifest))
    (tmp_path / "assets").mkdir(exist_ok=True)
    (tmp_path / "assets" / "icon.svg").write_text(SQUARE_SVG)
    write_skill(tmp_path)
    return tmp_path


def only_error(root: Path) -> str:
    found = openai_plugin_errors(root)
    assert len(found) == 1, found
    return found[0]


def test_valid_plugin_has_no_errors(tmp_path):
    assert openai_plugin_errors(make_plugin(tmp_path)) == []


def test_repo_manifest_has_no_errors():
    assert openai_plugin_errors(validate_plugin.ROOT) == []


def test_name_pattern(tmp_path):
    assert "name" in only_error(make_plugin(tmp_path, top={"name": "Conductor_Skill"}))


@pytest.mark.parametrize(
    "field,length",
    [
        ("shortDescription", 31),
        ("displayName", 31),
        ("longDescription", 4001),
        ("developerName", 81),
    ],
)
def test_text_field_too_long(tmp_path, field, length):
    assert field in only_error(make_plugin(tmp_path, **{field: "a" * length}))


def test_required_interface_key_missing(tmp_path):
    assert "category" in only_error(make_plugin(tmp_path, category=None))


def test_too_many_capabilities(tmp_path):
    assert "capabilities" in only_error(make_plugin(tmp_path, capabilities=["a"] * 21))


def test_capability_too_long(tmp_path):
    assert "capabilities" in only_error(make_plugin(tmp_path, capabilities=["a" * 121]))


def test_too_many_default_prompts(tmp_path):
    assert "defaultPrompt" in only_error(make_plugin(tmp_path, defaultPrompt=["a"] * 4))


def test_default_prompt_too_long(tmp_path):
    assert "defaultPrompt" in only_error(make_plugin(tmp_path, defaultPrompt=["a" * 129]))


def test_too_many_keywords(tmp_path):
    keywords = [f"k{i}" for i in range(26)]
    assert "keywords" in only_error(make_plugin(tmp_path, top={"keywords": keywords}))


def test_url_must_be_https(tmp_path):
    assert "websiteURL" in only_error(make_plugin(tmp_path, websiteURL="http://conductor-oss.org/"))


def test_url_placeholder_host(tmp_path):
    root = make_plugin(tmp_path, privacyPolicyURL="https://example.com/privacy")
    assert "privacyPolicyURL" in only_error(root)


def test_brand_color_format(tmp_path):
    assert "brandColor" in only_error(make_plugin(tmp_path, brandColor="blue"))


def test_brand_color_openai_green(tmp_path):
    assert "brandColor" in only_error(make_plugin(tmp_path, brandColor="#10a37f"))


def test_icon_path_prefix(tmp_path):
    assert "logo" in only_error(make_plugin(tmp_path, logo="assets/icon.svg"))


def test_icon_file_missing(tmp_path):
    assert "logo" in only_error(make_plugin(tmp_path, logo="./assets/none.svg"))


@pytest.mark.parametrize(
    "svg",
    [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 878 188"></svg>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"></svg>',
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"></svg>',
    ],
)
def test_logo_must_be_square(tmp_path, svg):
    root = make_plugin(tmp_path, logo="./assets/logo.svg")
    (root / "assets" / "logo.svg").write_text(svg)
    assert "logo" in only_error(root)


@pytest.mark.parametrize("suffix", ["Plugin", "MCP", "MCP Server"])
def test_display_name_suffix(tmp_path, suffix):
    assert "displayName" in only_error(make_plugin(tmp_path, displayName=f"Conductor {suffix}"))


def test_local_executor_flag(tmp_path):
    root = make_plugin(tmp_path, openai={"requires_local_executor": False})
    assert "requires_local_executor" in only_error(root)


def test_openai_block_missing(tmp_path):
    root = make_plugin(tmp_path, top={"extensions": {}})
    assert "extensions.com.openai" in only_error(root)


def test_skill_description_too_long(tmp_path):
    root = make_plugin(tmp_path)
    write_skill(root, description="a" * 1025)
    assert "description" in only_error(root)


def test_skill_identity_too_long(tmp_path):
    root = make_plugin(tmp_path)
    write_skill(root, folder="s" * 60)
    assert "conductor:" in only_error(root)


def test_skill_without_frontmatter(tmp_path):
    root = make_plugin(tmp_path)
    (root / "skills" / "conductor" / "SKILL.md").write_text("# Skill\n")
    assert "SKILL.md" in only_error(root)


def test_hooks_forbidden(tmp_path):
    root = make_plugin(tmp_path)
    (root / "hooks").mkdir()
    (root / "hooks" / "hooks.json").write_text("{}")
    assert "hooks" in only_error(root)


def test_apps_file_forbidden(tmp_path):
    root = make_plugin(tmp_path)
    (root / ".app.json").write_text("{}")
    assert "apps" in only_error(root)


def test_apps_key_forbidden(tmp_path):
    assert "apps" in only_error(make_plugin(tmp_path, top={"apps": "./.app.json"}))
