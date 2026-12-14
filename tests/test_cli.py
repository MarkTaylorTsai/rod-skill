from __future__ import annotations

import json
from pathlib import Path

import pytest

from rod_skill import __version__
from rod_skill.cli import main

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def _repo_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)
    for name in ("ROD_SKILL_MODE", "ROD_SKILL_LOG_LEVEL", "ROD_SKILL_DEFAULTS_PATH"):
        monkeypatch.delenv(name, raising=False)


def test_validate_defaults_to_root_manifest(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["validate"]) == 0

    assert capsys.readouterr().out == "OK: rod 1.0.0 (SKILL.md)\n"


def test_validate_accepts_several_manifests(capsys: pytest.CaptureFixture[str]) -> None:
    code = main(["validate", "skills/rod-architecture/skill.json", "skills/rod-goal-loop/skill.json"])

    out = capsys.readouterr().out
    assert code == 0
    assert "OK: rod-architecture 1.0.0" in out
    assert "OK: rod-goal-loop 1.0.0" in out


def test_validate_all_uses_defaults_file(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["validate", "--all"]) == 0

    lines = capsys.readouterr().out.splitlines()
    assert [line.split()[1] for line in lines] == ["rod", "rod-architecture", "rod-goal-loop"]


def test_validate_all_reports_id_mismatch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    defaults = tmp_path / "defaults.json"
    defaults.write_text(
        json.dumps({"skills": [{"id": "wrong-id", "path": "skills/rod-goal-loop/skill.json"}]}),
        encoding="utf-8",
    )
    monkeypatch.setenv("ROD_SKILL_DEFAULTS_PATH", str(defaults))

    assert main(["validate", "--all"]) == 1

    assert "defaults file lists 'wrong-id'" in capsys.readouterr().err


def test_validate_reports_every_failure_and_keeps_going(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    broken = tmp_path / "skill.json"
    broken.write_text("{not json", encoding="utf-8")

    code = main(["validate", str(broken), str(tmp_path / "missing.json"), "skill.json"])

    captured = capsys.readouterr()
    assert code == 1
    assert "not valid JSON" in captured.err
    assert "Manifest not found" in captured.err
    assert "OK: rod 1.0.0" in captured.out


def test_render_substitutes_environment(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("ROD_GOAL_LOOP_MAX_ITERATIONS", "9")

    assert main(["render", "skills/rod-goal-loop/skill.json"]) == 0

    rendered = json.loads(capsys.readouterr().out)
    assert rendered["configuration"]["max_iterations"] == "9"
    assert rendered["configuration"]["mode"] == "standard"


def test_render_fails_for_missing_manifest(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["render", "does-not-exist.json"]) == 1

    assert "Manifest not found" in capsys.readouterr().err


def test_config_json(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("ROD_SKILL_MODE", "Strict")

    assert main(["config", "--json"]) == 0

    assert json.loads(capsys.readouterr().out) == {
        "mode": "strict",
        "log_level": "INFO",
        "defaults_path": "config/rod.defaults.json",
        "defaults_exists": True,
    }


def test_config_rejects_invalid_mode(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("ROD_SKILL_MODE", "turbo")

    assert main(["config"]) == 1

    assert "ROD_SKILL_MODE must be one of" in capsys.readouterr().err


def test_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])

    assert exit_info.value.code == 0
    assert capsys.readouterr().out.strip() == f"rod-skill {__version__}"


def test_validate_all_works_from_another_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("ROD_SKILL_DEFAULTS_PATH", str(ROOT / "config" / "rod.defaults.json"))

    assert main(["validate", "--all"]) == 0

    out = capsys.readouterr().out
    assert "OK: rod 1.0.0" in out
    assert "OK: rod-architecture" in out
    assert "OK: rod-goal-loop" in out


def test_validate_all_reports_missing_defaults_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("ROD_SKILL_DEFAULTS_PATH", str(tmp_path / "nope.json"))

    assert main(["validate", "--all"]) == 1

    assert "Defaults file not found" in capsys.readouterr().err
