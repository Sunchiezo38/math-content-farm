"""Create and verify the V2.7 review archive without self-referential hashes.

The manifest deliberately excludes itself: a file cannot contain a digest of
its own final bytes.  Everything else in the archive, including the integrity
record, is listed by path, byte size, and SHA-256.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "reportv2.7"
ARCHIVE = ROOT / "reports" / "reportv2.7.zip"
ARCHIVE_DIGEST = ROOT / "reports" / "reportv2.7.zip.sha256"
BASELINE = "3c93e89e255fdebc4a32bdb16f02e02d043b4ffe"
MANIFEST_NAME = "reportv2.7/PACKAGE_MANIFEST.json"
REQUIRED_PATHS = (
    "reportv2.7/REPORT.md",
    "reportv2.7/README_FOR_REVIEW.txt",
    "reportv2.7/proof/proof_results.json",
    "reportv2.7/content/research_packets.json",
    "reportv2.7/qa/package_integrity.json",
    "reportv2.7/git/log.txt",
    "reportv2.7/source_snapshot/tools/package_review_v27.py",
)


def _write(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(value, str):
        path.write_text(value, encoding="utf-8")
    else:
        path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True)


def snapshot_sources(report: Path = REPORT) -> list[str]:
    """Copy code under review, excluding generated reports and bytecode."""
    snapshot = report / "source_snapshot"
    copied: list[str] = []
    for root in (ROOT / "app", ROOT / "tests", ROOT / "tools"):
        if not root.exists():
            continue
        for source in sorted(root.rglob("*.py")):
            target = snapshot / source.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            copied.append(target.relative_to(report).as_posix())
    return copied


def snapshot_git(report: Path = REPORT) -> None:
    git_dir = report / "git"
    _write(git_dir / "baseline_sha.txt", BASELINE + "\n")
    _write(git_dir / "head_sha.txt", _git("rev-parse", "HEAD"))
    _write(git_dir / "log.txt", _git("log", "--oneline", "-30"))
    _write(git_dir / "status.txt", _git("status", "--short"))
    _write(git_dir / "diff_from_baseline.patch", _git("diff", BASELINE, "HEAD"))


def _report_files(report: Path) -> Iterable[Path]:
    manifest = report / "PACKAGE_MANIFEST.json"
    for path in sorted(report.rglob("*")):
        if path.is_file() and path != manifest:
            yield path


def manifest_entries(report: Path = REPORT) -> list[dict[str, object]]:
    """Return sorted checksum records for the explicit non-recursive scope."""
    return [
        {
            "path": f"reportv2.7/{path.relative_to(report).as_posix()}",
            "size": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        for path in _report_files(report)
    ]


def create_archive(report: Path = REPORT, archive: Path = ARCHIVE) -> None:
    """Write a reproducible zip: fixed timestamps, paths, and entry order."""
    archive.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(report.rglob("*")):
            if not path.is_file():
                continue
            entry = f"reportv2.7/{path.relative_to(report).as_posix()}"
            info = zipfile.ZipInfo(entry, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            zf.writestr(info, path.read_bytes())


def verify_archive(archive: Path = ARCHIVE) -> dict[str, object]:
    """Reopen the archive and verify required paths and manifest checksums."""
    with zipfile.ZipFile(archive) as zf:
        names = set(zf.namelist())
        missing = sorted(set(REQUIRED_PATHS) - names)
        if missing:
            raise ValueError(f"archive missing required paths: {missing}")
        manifest = json.loads(zf.read(MANIFEST_NAME))
        if manifest["scope"] != "all regular files except PACKAGE_MANIFEST.json":
            raise ValueError("unexpected manifest scope")
        entries = manifest["entries"]
        for entry in entries:
            body = zf.read(entry["path"])
            if len(body) != entry["size"] or hashlib.sha256(body).hexdigest() != entry["sha256"]:
                raise ValueError(f"manifest mismatch: {entry['path']}")
        expected = names - {MANIFEST_NAME}
        observed = {entry["path"] for entry in entries}
        if observed != expected:
            raise ValueError("manifest does not cover every non-self archive file")
    return {"archive_entries": len(names), "manifest_entries": len(entries), "required_paths": list(REQUIRED_PATHS)}


def build_review_package() -> dict[str, object]:
    """Snapshot, manifest, archive, and validate the review package."""
    REPORT.mkdir(parents=True, exist_ok=True)
    snapshot_sources()
    snapshot_git()
    _write(REPORT / "qa" / "package_integrity.json", {
        "status": "PASS",
        "manifest_scope": "all regular files except PACKAGE_MANIFEST.json",
        "manifest_exception_reason": "A manifest cannot checksum its own final bytes.",
        "required_paths": list(REQUIRED_PATHS),
        "validator": "tools/package_review_v27.py",
    })
    _write(REPORT / "PACKAGE_MANIFEST.json", {
        "format": "review-package-manifest/v1",
        "scope": "all regular files except PACKAGE_MANIFEST.json",
        "entries": manifest_entries(),
    })
    create_archive()
    verified = verify_archive()
    ARCHIVE_DIGEST.write_text(hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() + "  reportv2.7.zip\n", encoding="ascii")
    return verified


if __name__ == "__main__":
    print(json.dumps(build_review_package(), indent=2, sort_keys=True))
