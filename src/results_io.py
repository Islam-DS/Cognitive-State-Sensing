"""Atomic result writes with a hash manifest.

Every file under results/ (and figures/) is written to a temporary path and renamed into
place only after it is closed, so a run killed mid-write never leaves a truncated file that
looks complete. Each completed write is recorded in results/MANIFEST.json with its SHA-256,
the script that wrote it and the git commit it was written at, so any number in the paper can
be traced to a file and the file to the code state that produced it.
"""

import contextlib
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "results" / "MANIFEST.json"
LOCK = MANIFEST.with_name("MANIFEST.lock")


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


CODE_PATHS = ("src", "experiments", "figures/make_figures.py", "requirements.txt")


def git_state() -> str:
    """HEAD commit, suffixed '+dirty' when tracked code differs from it. Only code paths are
    checked: result files, including this manifest, change during every run by design."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    commit = git("rev-parse", "--short", "HEAD") or "unknown"
    dirty = git("status", "--porcelain", "--untracked-files=no", "--", *CODE_PATHS)
    return commit + ("+dirty" if dirty else "")


@contextlib.contextmanager
def _manifest_lock():
    # several experiments may finish at once; O_EXCL makes creating the lock file atomic
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            time.sleep(0.1)
    try:
        yield
    finally:
        os.close(fd)
        LOCK.unlink()


def record(path: Path, writer: str | None = None, commit: str | None = None) -> None:
    path = Path(path).resolve()
    entry = {
        "sha256": sha256_of(path),
        "bytes": path.stat().st_size,
        "writer": writer or Path(sys.argv[0]).name,
        "commit": commit or git_state(),
        "written": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with _manifest_lock():
        manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
        manifest[path.relative_to(ROOT).as_posix()] = entry
        tmp = MANIFEST.with_name(MANIFEST.name + ".tmp")
        tmp.write_text(json.dumps(dict(sorted(manifest.items())), indent=1))
        os.replace(tmp, MANIFEST)


@contextlib.contextmanager
def atomic_open(path, mode="w", **kwargs):
    """Drop-in for open() in write mode: rename into place and record on clean exit only."""
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    try:
        with open(tmp, mode, **kwargs) as fh:
            yield fh
        os.replace(tmp, path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    record(path)


def write_json(path, obj, **kwargs) -> None:
    with atomic_open(path) as fh:
        json.dump(obj, fh, indent=2, **kwargs)


def write_csv(path, df) -> None:
    with atomic_open(path, "w", newline="") as fh:
        df.to_csv(fh, index=False)


def save_figure(fig, path, **kwargs) -> None:
    path = Path(path)
    with atomic_open(path, "wb") as fh:
        fig.savefig(fh, format=path.suffix.lstrip("."), **kwargs)


def verify() -> list[str]:
    """Paths whose current contents no longer match the manifest, or are missing."""
    manifest = json.loads(MANIFEST.read_text())
    return [rel for rel, entry in manifest.items()
            if not (ROOT / rel).exists() or sha256_of(ROOT / rel) != entry["sha256"]]


def adopt() -> None:
    """Record files written before this module existed. Each is labelled with the last commit
    that touched it, plus '+modified' if its contents differ from that commit, so the
    manifest states where a legacy file came from instead of implying it came from HEAD."""
    for folder in ("results", "figures"):
        for path in sorted((ROOT / folder).rglob("*")):
            rel = path.relative_to(ROOT).as_posix()
            if not path.is_file() or path.suffix not in {".json", ".csv", ".png", ".pdf"} \
                    or path.name == MANIFEST.name:
                continue
            last = subprocess.run(["git", "log", "-1", "--format=%h", "--", rel], cwd=ROOT,
                                  capture_output=True, text=True).stdout.strip()
            modified = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", rel],
                                      cwd=ROOT).returncode != 0
            label = f"legacy@{last}" + ("+modified" if modified else "") if last else "legacy, untracked"
            record(path, writer="legacy", commit=label)


if __name__ == "__main__":
    # `python src/results_io.py verify` checks every recorded file against its hash;
    # `python src/results_io.py adopt` records files that predate this module
    if sys.argv[1] == "verify":
        stale = verify()
        print("\n".join(stale) if stale else "all files match the manifest")
        sys.exit(1 if stale else 0)
    if sys.argv[1] == "adopt":
        adopt()
    if sys.argv[1] == "compare":
        # `compare <reference manifest> <path>...`: regenerated files whose SHA-256 differs
        # from the reference, or that are missing; exits 1 if any
        reference = json.loads(Path(sys.argv[2]).read_text())
        bad = [rel for rel in sys.argv[3:] if rel not in reference or not (ROOT / rel).exists()
               or sha256_of(ROOT / rel) != reference[rel]["sha256"]]
        print("\n".join(f"DIFFERS: {b}" for b in bad) if bad else f"all {len(sys.argv) - 3} files reproduce bit for bit")
        sys.exit(1 if bad else 0)
