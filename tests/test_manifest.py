from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import Draft7Validator

from rod_skill.config import RodConfig
from rod_skill.manifest import ManifestError, load_manifest, validate_manifest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATHS = [
    ROOT / "skill.json",
    ROOT / "skills/rod-architecture/skill.json",
    ROOT / "skills/rod-goal-loop/skill.json",
]


def test_load_repository_manifest() -> None:
    manifest = load_manifest(ROOT / "skill.json")

    assert manifest["id"] == "rod"
    assert manifest["version"] == "1.0.0"
    assert manifest["entrypoint"] == {"type": "markdown", "path": "SKILL.md"}
    assert manifest["runtime"]["requires_network"] is False
    assert manifest["security"]["secrets_required"] == []
    assert "select_rod_subskill" in manifest["capabilities"]
    assert "run_ratchet_goal_loop" in manifest["capabilities"]


def test_load_all_skill_manifests() -> None:
    for path in MANIFEST_PATHS:
        manifest = load_manifest(path)
        entrypoint = manifest["entrypoint"]

        assert manifest["version"] == "1.0.0"
        assert entrypoint["type"] == "markdown"
        assert entrypoint["path"].endswith("SKILL.md")
        assert (ROOT / entrypoint["path"]).is_file()
        assert manifest["runtime"]["requires_network"] is False
        assert manifest["security"]["secrets_required"] == []


def test_first_class_skill_ids() -> None:
    architecture = load_manifest(ROOT / "skills/rod-architecture/skill.json")
    goal_loop = load_manifest(ROOT / "skills/rod-goal-loop/skill.json")

    assert architecture["id"] == "rod-architecture"
    assert "apply_ratchet_oriented_architecture" in architecture["capabilities"]
    assert "run_ratchet_goal_loop" not in architecture["capabilities"]

    assert goal_loop["id"] == "rod-goal-loop"
    assert "run_ratchet_goal_loop" in goal_loop["capabilities"]
    assert goal_loop["configuration"]["max_iterations"] == "5"


def test_validate_manifest_rejects_missing_required_field() -> None:
    with pytest.raises(ManifestError, match="description"):
        validate_manifest(
            {
                "manifest_version": "1.0.0",
                "id": "rod",
                "name": "ROD",
                "version": "1.0.0",
                "entrypoint": {"type": "markdown", "path": "SKILL.md"},
                "security": {"secret_handling_policy": "Use env vars."},
            }
        )


def test_config_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ROD_SKILL_MODE", "strict")
    monkeypatch.setenv("ROD_SKILL_LOG_LEVEL", "debug")
    monkeypatch.setenv("ROD_SKILL_DEFAULTS_PATH", "config/custom.json")

    config = RodConfig.from_env()

    assert config.mode == "strict"
    assert config.log_level == "DEBUG"
    assert str(config.defaults_path) == "config/custom.json"


def test_manifests_match_portable_json_schema() -> None:
    schema = json.loads((ROOT / "schemas/skill.schema.json").read_text(encoding="utf-8"))
    Draft7Validator.check_schema(schema)
    validator = Draft7Validator(schema)

    for path in MANIFEST_PATHS:
        manifest = json.loads(path.read_text(encoding="utf-8"))
        errors = sorted(validator.iter_errors(manifest), key=lambda error: list(error.path))

        assert errors == []


def _minimal_manifest(**overrides: object) -> dict[str, object]:
    manifest: dict[str, object] = {
        "manifest_version": "1.0.0",
        "id": "demo",
        "name": "Demo",
        "version": "1.0.0",
        "description": "Demo skill.",
        "entrypoint": {"type": "markdown", "path": "SKILL.md"},
        "security": {"secret_handling_policy": "Use env vars."},
    }
    manifest.update(overrides)
    return manifest


def _write_package(tmp_path: Path, manifest: dict[str, object], *files: str) -> Path:
    for name in files:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("# skill\n", encoding="utf-8")
    path = tmp_path / "skill.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    return path


def test_load_manifest_is_independent_of_working_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)

    manifest = load_manifest(ROOT / "skills/rod-goal-loop/skill.json")

    assert manifest["id"] == "rod-goal-loop"


def test_load_manifest_rejects_missing_entrypoint_file(tmp_path: Path) -> None:
    path = _write_package(tmp_path, _minimal_manifest())

    with pytest.raises(ManifestError, match="entrypoint file not found"):
        load_manifest(path)


def test_load_manifest_rejects_missing_required_file(tmp_path: Path) -> None:
    manifest = _minimal_manifest(
        files=[
            {"path": "SKILL.md", "role": "instructions", "required": True},
            {"path": "extra/notes.md", "role": "notes", "required": True},
            {"path": "optional.json", "role": "config", "required": False},
        ]
    )
    path = _write_package(tmp_path, manifest, "SKILL.md")

    with pytest.raises(ManifestError, match="extra/notes.md"):
        load_manifest(path)


def test_load_manifest_can_skip_file_checks(tmp_path: Path) -> None:
    path = _write_package(tmp_path, _minimal_manifest())

    assert load_manifest(path, check_files=False)["id"] == "demo"


@pytest.mark.parametrize("entry", ["/etc/SKILL.md", "../SKILL.md", "C:/skills/SKILL.md"])
def test_load_manifest_rejects_paths_outside_package(tmp_path: Path, entry: str) -> None:
    path = _write_package(tmp_path, _minimal_manifest(entrypoint={"type": "markdown", "path": entry}))

    with pytest.raises(ManifestError, match="relative path|leave the skill package"):
        load_manifest(path)


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"id": "Not Valid"}, "id must use"),
        ({"name": ""}, "name must be a non-empty string"),
        ({"version": 1}, "version must be a non-empty string"),
        ({"entrypoint": {"type": "markdown", "path": "README.md"}}, "SKILL.md"),
        ({"entrypoint": {"type": "python", "path": "SKILL.md"}}, "markdown"),
        ({"security": {"secret_handling_policy": " "}}, "secret_handling_policy"),
        ({"files": [{"path": "SKILL.md", "role": "instructions"}]}, "required must be true or false"),
        ({"files": ["SKILL.md"]}, "must be an object"),
    ],
)
def test_validate_manifest_rejects_malformed_fields(overrides: dict[str, object], message: str) -> None:
    with pytest.raises(ManifestError, match=message):
        validate_manifest(_minimal_manifest(**overrides))


@pytest.mark.parametrize(
    ("variable", "value"),
    [("ROD_SKILL_MODE", "turbo"), ("ROD_SKILL_LOG_LEVEL", "loud")],
)
def test_config_rejects_unknown_values(monkeypatch: pytest.MonkeyPatch, variable: str, value: str) -> None:
    monkeypatch.setenv(variable, value)

    with pytest.raises(ValueError, match=variable):
        RodConfig.from_env()


def test_config_loads_defaults_file(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ROD_SKILL_DEFAULTS_PATH", str(ROOT / "config/rod.defaults.json"))

    defaults = RodConfig.from_env().load_defaults()

    assert [skill["id"] for skill in defaults["skills"]] == ["rod-architecture", "rod-goal-loop"]


def test_package_versions_agree() -> None:
    import rod_skill

    try:
        import tomllib
    except ModuleNotFoundError:  # pragma: no cover - Python 3.10 compatibility
        import tomli as tomllib

    with (ROOT / "pyproject.toml").open("rb") as file:
        project_version = tomllib.load(file)["project"]["version"]

    assert rod_skill.__version__ == project_version
