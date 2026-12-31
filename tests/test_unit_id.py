"""Tests for the change-spec-author unit id allocator."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
ALLOCATOR = REPO_ROOT / "skills" / "change-spec-author" / "scripts" / "next_unit_id.py"


def _allocate(
    changes_dir: Path,
    state_dir: Path | None = None,
    change_type: str = "feat",
) -> str:
    command = [
        sys.executable,
        str(ALLOCATOR),
        change_type,
        "--changes-dir",
        str(changes_dir),
    ]
    if state_dir is not None:
        command.extend(("--state-dir", str(state_dir)))
    result = subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def test_allocator_scans_active_archived_and_retired_units(tmp_path: Path) -> None:
    changes_dir = tmp_path / "changes"
    (changes_dir / "feat-7-active").mkdir(parents=True)
    (changes_dir / "archive" / "bugfix-11-archived").mkdir(parents=True)
    (changes_dir / "archive" / "refactor-9-older").mkdir()
    (changes_dir / "retired" / "feat-14-superseded").mkdir(parents=True)

    assert _allocate(changes_dir, tmp_path / "state", "perf") == "perf-15"


def test_allocator_persists_reservations_before_unit_directory_exists(
    tmp_path: Path,
) -> None:
    changes_dir = tmp_path / "changes"
    changes_dir.mkdir()
    state_dir = tmp_path / "state"

    assert _allocate(changes_dir, state_dir, "feat") == "feat-1"
    assert _allocate(changes_dir, state_dir, "refactor") == "refactor-2"


def test_concurrent_allocations_are_unique(tmp_path: Path) -> None:
    changes_dir = tmp_path / "changes"
    (changes_dir / "archive" / "docs-12-existing").mkdir(parents=True)
    state_dir = tmp_path / "state"

    with ThreadPoolExecutor(max_workers=8) as executor:
        allocated = list(
            executor.map(
                lambda _: _allocate(changes_dir, state_dir),
                range(8),
            )
        )

    assert len(set(allocated)) == 8
    assert {int(unit_id.removeprefix("feat-")) for unit_id in allocated} == set(
        range(13, 21)
    )


def test_default_reservation_state_is_shared_by_git_worktrees(
    tmp_path: Path,
) -> None:
    repository = tmp_path / "repository"
    repository.mkdir()
    subprocess.run(["git", "init", "-q", str(repository)], check=True)
    subprocess.run(
        ["git", "-C", str(repository), "config", "user.email", "test@example.com"],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(repository), "config", "user.name", "Test"], check=True
    )
    changes_dir = repository / "docs" / "changes"
    changes_dir.mkdir(parents=True)
    (changes_dir / ".gitkeep").touch()
    subprocess.run(["git", "-C", str(repository), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(repository), "commit", "-qm", "initial"], check=True
    )

    second_worktree = tmp_path / "second-worktree"
    subprocess.run(
        [
            "git",
            "-C",
            str(repository),
            "worktree",
            "add",
            "-qb",
            "second",
            str(second_worktree),
        ],
        check=True,
    )

    assert _allocate(changes_dir, change_type="feat") == "feat-1"
    # A worktree still using the previous allocator sees that reservation.
    legacy = repository / ".git/nano-multiagent/change-unit-ids"
    assert (legacy / "last-number").read_text().strip() == "1"
    assert (
        _allocate(second_worktree / "docs" / "changes", change_type="bugfix")
        == "bugfix-2"
    )


def test_first_use_inside_project_and_legacy_reservation(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    legacy = tmp_path / ".git/nano-multiagent/change-unit-ids"
    legacy.mkdir(parents=True)
    (legacy / "last-number").write_text("17\n")
    nested = tmp_path / "src"
    nested.mkdir()
    result = subprocess.run(
        [sys.executable, str(ALLOCATOR), "feat"],
        cwd=nested,
        check=True,
        capture_output=True,
        text=True,
    )
    assert result.stdout.strip() == "feat-18"
    assert (tmp_path / "docs/changes").is_dir()
    assert (legacy / "last-number").read_text().strip() == "18"


def test_slug_mode_skips_ids_when_project_not_opted_in(tmp_path: Path) -> None:
    changes_dir = tmp_path / "changes"
    changes_dir.mkdir()
    state_dir = tmp_path / "state"

    res = subprocess.run(
        [
            sys.executable,
            str(ALLOCATOR),
            "feat",
            "plain-project",
            "--changes-dir",
            str(changes_dir),
            "--state-dir",
            str(state_dir),
            "--json",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    payload = json.loads(res.stdout)
    assert payload["unit_id"] == "feat-1"
    assert payload["unit_dir"] == "feat-1-plain-project"
    assert payload["registry_path"] is None
    assert (changes_dir / "feat-1-plain-project").is_dir()
    assert not (changes_dir / "ids").exists()


def test_slug_mode_auto_registers_global_number_and_blocks_cross_type_git_collision(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-b", "main", "-q", str(repo)], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "config", "user.email", "test@example.com"], check=True
    )
    subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test"], check=True)
    (repo / "docs/changes/ids").mkdir(parents=True)
    (repo / "docs/changes/ids/10.md").write_text("feat-10-existing\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "base"], check=True)

    # Invalid slug fails without advancing counter or creating directories.
    bad = subprocess.run(
        [sys.executable, str(ALLOCATOR), "feat", "Bad_Slug"],
        cwd=repo,
        capture_output=True,
        text=True,
    )
    assert bad.returncode != 0
    assert not (repo / ".git/nano-multiagent/change-unit-ids/last-number").exists()

    # Two independent clones allocating from the same base (cross-type: feat-11 vs bugfix-11)
    # both write docs/changes/ids/11.md and trigger Git add/add conflict on merge.
    subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "pr-a"], check=True)
    res_a = subprocess.run(
        [
            sys.executable,
            str(ALLOCATOR),
            "feat",
            "alpha",
            "--state-dir",
            str(tmp_path / "state-a"),
        ],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    assert res_a.stdout.splitlines() == [
        "feat-11-alpha",
        "registered: docs/changes/ids/11.md",
    ]
    assert (repo / "docs/changes/ids/11.md").read_bytes() == b"feat-11-alpha\n"
    (repo / "docs/changes/feat-11-alpha/spec.md").write_text("# a\n", encoding="utf-8")
    subprocess.run(
        [
            "git",
            "-C",
            str(repo),
            "add",
            "docs/changes/feat-11-alpha",
            "docs/changes/ids/11.md",
        ],
        check=True,
    )
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "pr-a"], check=True)

    subprocess.run(["git", "-C", str(repo), "checkout", "-q", "main"], check=True)
    subprocess.run(["git", "-C", str(repo), "checkout", "-qb", "pr-b"], check=True)
    res_b = subprocess.run(
        [
            sys.executable,
            str(ALLOCATOR),
            "bugfix",
            "beta",
            "--state-dir",
            str(tmp_path / "state-b"),
        ],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    assert res_b.stdout.splitlines() == [
        "bugfix-11-beta",
        "registered: docs/changes/ids/11.md",
    ]
    assert (repo / "docs/changes/ids/11.md").read_bytes() == b"bugfix-11-beta\n"
    (repo / "docs/changes/bugfix-11-beta/fix.md").write_text("# b\n", encoding="utf-8")
    subprocess.run(
        [
            "git",
            "-C",
            str(repo),
            "add",
            "docs/changes/bugfix-11-beta",
            "docs/changes/ids/11.md",
        ],
        check=True,
    )
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "pr-b"], check=True)

    subprocess.run(["git", "-C", str(repo), "checkout", "-q", "main"], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "merge", "--no-ff", "-q", "pr-a"], check=True
    )
    conflict = subprocess.run(
        ["git", "-C", str(repo), "merge", "--no-ff", "pr-b"],
        capture_output=True,
        text=True,
    )
    assert conflict.returncode != 0
    assert "docs/changes/ids/11.md" in (conflict.stdout + conflict.stderr)
