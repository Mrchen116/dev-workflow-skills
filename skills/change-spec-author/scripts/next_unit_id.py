#!/usr/bin/env python3
"""Atomically reserve the next change-unit id and optionally scaffold & register it."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


UNIT_DIR_PATTERN = re.compile(r"^(?:feat|bugfix|refactor|perf|docs|chore)-(\d+)(?:-|$)")
REGISTRY_STEM_PATTERN = re.compile(
    r"^(?:(?:feat|bugfix|refactor|perf|docs|chore)-)?(\d+)$"
)
SLUG_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")
CHANGE_TYPES = ("feat", "bugfix", "refactor", "perf", "docs", "chore")
NON_UNIT_TOP_DIRS = frozenset({"archive", "retired", "ids"})


@dataclass(frozen=True)
class AllocationResult:
    """Result of reserving a change-unit id (and optionally creating its dir/registry)."""

    number: int
    unit_id: str
    unit_dir: str | None = None
    unit_path: Path | None = None
    registry_path: Path | None = None


def existing_numbers(changes_dir: Path) -> set[int]:
    """Collect unit numbers from active, archived, retired dirs and ids/ registry."""
    numbers: set[int] = set()
    for parent in (
        changes_dir,
        changes_dir / "archive",
        changes_dir / "retired",
    ):
        if not parent.is_dir():
            continue
        for child in parent.iterdir():
            if not child.is_dir() or child.name in NON_UNIT_TOP_DIRS:
                continue
            match = UNIT_DIR_PATTERN.match(child.name)
            if match:
                numbers.add(int(match.group(1)))
    ids_dir = changes_dir / "ids"
    if ids_dir.is_dir():
        for child in ids_dir.iterdir():
            if child.is_file() and child.name.endswith(".md"):
                match = REGISTRY_STEM_PATTERN.match(child.name[:-3])
                if match:
                    numbers.add(int(match.group(1)))
    return numbers


def git_common_dir(changes_dir: Path) -> Path:
    """Return the shared Git directory used by every worktree in this clone."""
    result = subprocess.run(
        [
            "git",
            "-C",
            str(changes_dir),
            "rev-parse",
            "--path-format=absolute",
            "--git-common-dir",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        message = result.stderr.strip() or "not inside a Git repository"
        raise ValueError(message)
    return Path(result.stdout.strip())


def read_last_reservation(counter_path: Path) -> int:
    """Read the largest locally reserved number, tolerating a fresh state dir."""
    if not counter_path.exists():
        return 0
    value = counter_path.read_text(encoding="utf-8").strip()
    if not value.isdecimal():
        raise ValueError(f"invalid reservation state: {counter_path}")
    return int(value)


def write_last_reservation(counter_path: Path, number: int) -> None:
    """Replace reservation state atomically while the allocation lock is held."""
    with tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8",
        newline="\n",
        dir=counter_path.parent,
        prefix=f".{counter_path.name}.",
        delete=False,
    ) as temporary:
        temporary.write(f"{number}\n")
        temporary.flush()
        os.fsync(temporary.fileno())
        temporary_path = Path(temporary.name)
    os.replace(temporary_path, counter_path)


@contextmanager
def allocation_lock(path: Path):
    """Serialize reservations across worktrees and allocator processes."""
    with path.open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            if lock.seek(0, os.SEEK_END) == 0:
                lock.write(b"0")
                lock.flush()
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        # Both operating systems release this lock when the handle closes.
        yield


def reserve_next_number(changes_dir: Path, state_dir: Path) -> int:
    """Reserve a unique number across concurrent processes and worktrees."""
    state_dir.mkdir(parents=True, exist_ok=True)
    lock_path = state_dir / "allocation.lock"
    counter_path = state_dir / "last-number"

    with allocation_lock(lock_path):
        last_reserved = read_last_reservation(counter_path)
        next_number = (
            max(max(existing_numbers(changes_dir), default=0), last_reserved) + 1
        )
        write_last_reservation(counter_path, next_number)
        return next_number


def allocate_unit(
    changes_dir: Path,
    state_dir: Path,
    change_type: str,
    *,
    slug: str | None = None,
    register: bool | None = None,
) -> AllocationResult:
    """Reserve the next global number and optionally create unit dir & ids/<num>.md.

    When ``slug`` is omitted, behaves strictly as a number allocator (creating no
    files under ``changes_dir``). When ``slug`` is provided, creates
    ``<changes_dir>/<type>-<num>-<slug>/`` and writes
    ``<changes_dir>/ids/<num>.md`` (LF UTF-8, single line ``<unit-dir>\\n``) when
    ``register`` is True or when ``register`` is None and ``<changes_dir>/ids``
    already exists in the project.
    """
    if change_type not in CHANGE_TYPES:
        raise ValueError(
            f"unsupported change type {change_type!r}; expected one of {CHANGE_TYPES}"
        )
    cleaned_slug: str | None = None
    if slug is not None:
        cleaned_slug = slug.strip()
        if SLUG_PATTERN.fullmatch(cleaned_slug) is None:
            raise ValueError(
                f"invalid unit slug {slug!r}; expected lowercase ASCII kebab-case "
                "matching ^[a-z0-9][a-z0-9-]*$"
            )
    elif register is True:
        raise ValueError(
            "--register requires a <slug> so the unit directory name is known"
        )

    state_dir.mkdir(parents=True, exist_ok=True)
    lock_path = state_dir / "allocation.lock"
    counter_path = state_dir / "last-number"

    with allocation_lock(lock_path):
        last_reserved = read_last_reservation(counter_path)
        next_number = (
            max(max(existing_numbers(changes_dir), default=0), last_reserved) + 1
        )
        unit_id = f"{change_type}-{next_number}"
        if cleaned_slug is None:
            write_last_reservation(counter_path, next_number)
            return AllocationResult(number=next_number, unit_id=unit_id)

        unit_dir = f"{unit_id}-{cleaned_slug}"
        unit_path = changes_dir / unit_dir
        ids_dir = changes_dir / "ids"
        should_register = (register is True) or (register is None and ids_dir.is_dir())
        registry_path = ids_dir / f"{next_number}.md" if should_register else None

        if unit_path.exists() or (
            registry_path is not None
            and (registry_path.exists() or registry_path.is_symlink())
        ):
            raise ValueError(
                f"target unit or registry already exists for #{next_number}: "
                f"{unit_path}"
            )

        write_last_reservation(counter_path, next_number)
        unit_path.mkdir(parents=True, exist_ok=False)
        if registry_path is not None:
            ids_dir.mkdir(parents=True, exist_ok=True)
            with registry_path.open("w", encoding="utf-8", newline="\n") as handle:
                handle.write(f"{unit_dir}\n")

        return AllocationResult(
            number=next_number,
            unit_id=unit_id,
            unit_dir=unit_dir,
            unit_path=unit_path,
            registry_path=registry_path,
        )


def _display_path(path: Path, repo_root: Path | None) -> str:
    if repo_root is not None:
        try:
            return path.resolve().relative_to(repo_root.resolve()).as_posix()
        except ValueError:
            pass
    return path.as_posix()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Allocate the next global docs/changes unit id."
    )
    parser.add_argument("change_type", choices=CHANGE_TYPES)
    parser.add_argument(
        "slug",
        nargs="?",
        default=None,
        help=(
            "Optional lowercase kebab-case short description. When provided, "
            "creates docs/changes/<type>-<num>-<slug>/ and automatically writes "
            "docs/changes/ids/<num>.md if docs/changes/ids/ exists."
        ),
    )
    parser.add_argument(
        "--changes-dir",
        type=Path,
        default=None,
        help="Path to docs/changes (default: <git-toplevel>/docs/changes).",
    )
    parser.add_argument(
        "--state-dir",
        type=Path,
        help=(
            "Shared reservation state directory. Defaults to "
            "the clone's shared Git directory."
        ),
    )
    reg_group = parser.add_mutually_exclusive_group()
    reg_group.add_argument(
        "--register",
        action="store_true",
        help="Force writing docs/changes/ids/<num>.md even if ids/ does not exist yet.",
    )
    reg_group.add_argument(
        "--no-register",
        action="store_true",
        help="Skip writing docs/changes/ids/<num>.md even if ids/ exists.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit structured JSON output.",
    )
    args = parser.parse_args()

    register_opt: bool | None = None
    if args.register:
        register_opt = True
    elif args.no_register:
        register_opt = False

    repo_root: Path | None = None
    try:
        if args.changes_dir is None:
            root = subprocess.run(
                ["git", "rev-parse", "--show-toplevel"],
                text=True,
                capture_output=True,
                check=True,
            ).stdout.strip()
            repo_root = Path(root)
            args.changes_dir = repo_root / "docs" / "changes"
        args.changes_dir.mkdir(parents=True, exist_ok=True)
        if args.state_dir is None:
            shared = git_common_dir(args.changes_dir)
            # Older project worktrees can allocate concurrently in a fresh clone.
            # Use their on-disk namespace even before it has been created.
            args.state_dir = shared / "nano-multiagent" / "change-unit-ids"
        result = allocate_unit(
            args.changes_dir,
            args.state_dir,
            args.change_type,
            slug=args.slug,
            register=register_opt,
        )
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))

    if args.as_json:
        print(
            json.dumps(
                {
                    "number": result.number,
                    "unit_id": result.unit_id,
                    "unit_dir": result.unit_dir,
                    "unit_path": (
                        _display_path(result.unit_path, repo_root)
                        if result.unit_path is not None
                        else None
                    ),
                    "registry_path": (
                        _display_path(result.registry_path, repo_root)
                        if result.registry_path is not None
                        else None
                    ),
                },
                ensure_ascii=False,
            )
        )
        return 0

    if result.unit_dir is None:
        print(result.unit_id)
    else:
        print(result.unit_dir)
        if result.registry_path is not None:
            print(f"registered: {_display_path(result.registry_path, repo_root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
