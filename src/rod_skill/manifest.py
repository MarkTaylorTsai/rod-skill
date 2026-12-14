"""Manifest loading and validation utilities.

This module keeps configuration safe by supporting environment variable
placeholders instead of hardcoded sensitive values. Supported syntax:

- ${NAME}: require NAME to exist in the environment.
- ${NAME:-default}: use default when NAME is absent.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path, PurePosixPath
from typing import Any

_ENV_PATTERN = re.compile(r"\$\{([A-Z_][A-Z0-9_]*)(?::-(.*?))?\}")
_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")
_REQUIRED_STRING_FIELDS = ("manifest_version", "id", "name", "version", "description")
_REQUIRED_TOP_LEVEL_FIELDS = {
    "manifest_version",
    "id",
    "name",
    "version",
    "description",
    "entrypoint",
    "security",
}


class ManifestError(ValueError):
    """Raised when a skill manifest cannot be loaded or validated."""


def _substitute_env(value: str) -> str:
    """Replace ${ENV_VAR} and ${ENV_VAR:-default} placeholders in a string."""

    def replace(match: re.Match[str]) -> str:
        name = match.group(1)
        default = match.group(2)
        env_value = os.getenv(name)

        if env_value is not None:
            return env_value
        if default is not None:
            return default
        raise ManifestError(f"Missing required environment variable: {name}")

    return _ENV_PATTERN.sub(replace, value)


def render_manifest(value: Any) -> Any:
    """Recursively render environment placeholders in manifest data."""

    if isinstance(value, str):
        return _substitute_env(value)
    if isinstance(value, list):
        return [render_manifest(item) for item in value]
    if isinstance(value, dict):
        return {key: render_manifest(item) for key, item in value.items()}
    return value


def load_manifest(
    path: str | Path = "skill.json",
    *,
    render_env: bool = True,
    check_files: bool = True,
    root: str | Path | None = None,
) -> dict[str, Any]:
    """Load a manifest JSON file, render env placeholders, and validate it.

    When ``check_files`` is true, the entrypoint and every file marked
    ``required: true`` must exist. Paths in a manifest are relative to the skill
    package root. Pass ``root`` to set it explicitly; otherwise the manifest's
    own directory and then its parent directories are searched for the
    entrypoint, so ``skills/<id>/skill.json`` can keep repository-relative paths.
    """

    manifest_path = Path(path)
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ManifestError(f"Manifest not found: {manifest_path}") from exc
    except json.JSONDecodeError as exc:
        raise ManifestError(f"Manifest is not valid JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise ManifestError("Manifest root must be a JSON object")

    rendered = render_manifest(data) if render_env else data
    validate_manifest(rendered)
    if check_files:
        package_root = Path(root) if root is not None else find_package_root(manifest_path, rendered)
        validate_manifest_files(rendered, package_root)
    return rendered


def _check_relative_path(value: str, field: str) -> PurePosixPath:
    relative = PurePosixPath(value.replace("\\", "/"))
    if relative.is_absolute() or (relative.parts and relative.parts[0].endswith(":")):
        raise ManifestError(f"{field} must be a relative path: {value}")
    if ".." in relative.parts:
        raise ManifestError(f"{field} must not leave the skill package: {value}")
    return relative


def find_package_root(manifest_path: str | Path, manifest: dict[str, Any]) -> Path:
    """Return the directory that manifest-relative paths resolve against.

    The manifest's directory is tried first, then each parent directory. The
    first directory that contains the entrypoint wins. When none does, the
    manifest's own directory is returned so the error names a sensible path.
    """

    manifest_dir = Path(manifest_path).resolve().parent
    entry = manifest.get("entrypoint", {}).get("path", "")
    relative = _check_relative_path(str(entry), "entrypoint.path")
    for candidate in (manifest_dir, *manifest_dir.parents):
        if (candidate / relative).is_file():
            return candidate
    return manifest_dir


def validate_manifest_files(manifest: dict[str, Any], root: str | Path) -> None:
    """Check that the entrypoint and required files exist under ``root``."""

    base = Path(root)
    entry = _check_relative_path(manifest["entrypoint"]["path"], "entrypoint.path")
    if not (base / entry).is_file():
        raise ManifestError(f"entrypoint file not found: {entry} (package root: {base})")

    missing = []
    for item in manifest.get("files", []):
        relative = _check_relative_path(item["path"], "files[].path")
        if item.get("required") and not (base / relative).exists():
            missing.append(str(relative))
    if missing:
        raise ManifestError("Required files are missing: " + ", ".join(missing))


def validate_manifest(manifest: dict[str, Any]) -> None:
    """Validate the minimum required manifest shape.

    This is intentionally conservative and platform-neutral. Host platforms may
    enforce additional schema rules.
    """

    missing = sorted(_REQUIRED_TOP_LEVEL_FIELDS - manifest.keys())
    if missing:
        raise ManifestError("Missing required manifest fields: " + ", ".join(missing))

    for field in _REQUIRED_STRING_FIELDS:
        value = manifest[field]
        if not isinstance(value, str) or not value.strip():
            raise ManifestError(f"{field} must be a non-empty string")
    if not _ID_PATTERN.fullmatch(manifest["id"]):
        raise ManifestError("id must use lowercase letters, digits, and dashes, starting with a letter or digit")

    entrypoint = manifest.get("entrypoint")
    if not isinstance(entrypoint, dict):
        raise ManifestError("entrypoint must be an object")
    if entrypoint.get("type") != "markdown":
        raise ManifestError("entrypoint.type must be 'markdown'")
    path = entrypoint.get("path")
    if not path or not isinstance(path, str):
        raise ManifestError("entrypoint.path is required")
    if PurePosixPath(path.replace("\\", "/")).name != "SKILL.md":
        raise ManifestError("entrypoint.path must point to a SKILL.md file")

    security = manifest.get("security")
    if not isinstance(security, dict):
        raise ManifestError("security must be an object")
    policy = security.get("secret_handling_policy")
    if not isinstance(policy, str) or not policy.strip():
        raise ManifestError("security.secret_handling_policy is required")

    runtime = manifest.get("runtime", {})
    if runtime and not isinstance(runtime, dict):
        raise ManifestError("runtime must be an object when provided")

    files = manifest.get("files", [])
    if files and not isinstance(files, list):
        raise ManifestError("files must be a list when provided")
    for index, item in enumerate(files or []):
        if not isinstance(item, dict):
            raise ManifestError(f"files[{index}] must be an object")
        for key in ("path", "role"):
            if not isinstance(item.get(key), str) or not item[key]:
                raise ManifestError(f"files[{index}].{key} must be a non-empty string")
        if not isinstance(item.get("required"), bool):
            raise ManifestError(f"files[{index}].required must be true or false")
