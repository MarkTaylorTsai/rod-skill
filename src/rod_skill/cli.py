"""Command line interface for ROD Skill helper tooling."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .config import RodConfig
from .manifest import ManifestError, load_manifest

ROOT_MANIFEST = Path("skill.json")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rod-skill")
    parser.add_argument("--version", action="version", version=f"rod-skill {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate", help="validate one or more skill manifests")
    validate.add_argument(
        "manifests",
        nargs="*",
        metavar="manifest",
        help="manifest paths (default: skill.json)",
    )
    validate.add_argument(
        "--all",
        action="store_true",
        help="validate skill.json plus every skill listed in the defaults file",
    )

    render = subparsers.add_parser("render", help="render a skill manifest after environment substitution")
    render.add_argument("manifest", nargs="?", default=str(ROOT_MANIFEST))

    config = subparsers.add_parser("config", help="print resolved helper config")
    config.add_argument("--json", action="store_true", help="print configuration as JSON instead of text")

    return parser


def _manifests_from_defaults(config: RodConfig) -> list[tuple[Path, str | None]]:
    """Return the root manifest plus each skill manifest named in the defaults file."""

    defaults = config.load_defaults()
    skills = defaults.get("skills", [])
    if not isinstance(skills, list):
        raise ValueError(f"'skills' must be a list in {config.defaults_path}")

    base = _repository_root(config.defaults_path)
    manifests: list[tuple[Path, str | None]] = [(base / ROOT_MANIFEST, None)]
    for index, skill in enumerate(skills):
        if not isinstance(skill, dict) or not skill.get("path"):
            raise ValueError(f"skills[{index}] needs a 'path' in {config.defaults_path}")
        manifests.append((base / skill["path"], skill.get("id")))
    return manifests


def _repository_root(defaults_path: Path) -> Path:
    """Return the directory that the defaults file's skill paths are relative to.

    That is the nearest directory, starting at the defaults file's own folder
    and walking up, that holds the root ``skill.json``. This lets
    ``validate --all`` run from any working directory when
    ``ROD_SKILL_DEFAULTS_PATH`` points at the repository's defaults file.
    If no such directory exists, the current directory is used.
    """

    start = defaults_path.resolve().parent
    for candidate in (start, *start.parents):
        if (candidate / ROOT_MANIFEST).is_file():
            return candidate
    return Path.cwd()


def _validate(args: argparse.Namespace) -> int:
    targets: list[tuple[Path, str | None]] = [(Path(path), None) for path in args.manifests]
    if args.all:
        targets.extend(_manifests_from_defaults(RodConfig.from_env()))
    if not targets:
        targets = [(ROOT_MANIFEST, None)]

    failures = 0
    for path, expected_id in targets:
        try:
            manifest = load_manifest(path)
            if expected_id is not None and manifest["id"] != expected_id:
                raise ManifestError(f"id is {manifest['id']!r} but the defaults file lists {expected_id!r}")
        except ManifestError as exc:
            failures += 1
            print(f"ERROR: {path}: {exc}", file=sys.stderr)
            continue
        print(f"OK: {manifest['id']} {manifest['version']} ({manifest['entrypoint']['path']})")
    return 1 if failures else 0


def _config(args: argparse.Namespace) -> int:
    config = RodConfig.from_env()
    values = {
        "mode": config.mode,
        "log_level": config.log_level,
        "defaults_path": str(config.defaults_path),
        "defaults_exists": config.defaults_path.is_file(),
    }
    if args.json:
        print(json.dumps(values, ensure_ascii=False, indent=2))
    else:
        for key, value in values.items():
            print(f"{key}={str(value).lower() if isinstance(value, bool) else value}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "validate":
            return _validate(args)

        if args.command == "render":
            manifest = load_manifest(Path(args.manifest))
            print(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True))
            return 0

        if args.command == "config":
            return _config(args)

    except (ManifestError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
