import hashlib
import json
import tempfile
from pathlib import Path

from tools.package_review_v27 import MANIFEST_NAME, create_archive, manifest_entries, verify_archive


def test_manifest_has_explicit_non_recursive_scope_and_archive_verifies():
    # The host's global pytest temp root can be ACL-restricted, so keep this
    # isolated fixture under the writable repository for the test duration.
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temporary:
        report = Path(temporary) / "reportv2.7"
        (report / "proof").mkdir(parents=True)
        (report / "proof" / "proof_results.json").write_text("[]\n", encoding="utf-8")
        (report / "REPORT.md").write_text("report\n", encoding="utf-8")
        (report / "README_FOR_REVIEW.txt").write_text("review\n", encoding="utf-8")
        (report / "content").mkdir()
        (report / "content" / "research_packets.json").write_text("[]\n", encoding="utf-8")
        (report / "qa").mkdir()
        (report / "qa" / "package_integrity.json").write_text("{}\n", encoding="utf-8")
        (report / "git").mkdir()
        (report / "git" / "log.txt").write_text("log\n", encoding="utf-8")
        (report / "source_snapshot" / "tools").mkdir(parents=True)
        (report / "source_snapshot" / "tools" / "package_review_v27.py").write_text("tool\n", encoding="utf-8")
        entries = manifest_entries(report)
        (report / "PACKAGE_MANIFEST.json").write_text(json.dumps({
            "scope": "all regular files except PACKAGE_MANIFEST.json", "entries": entries,
        }), encoding="utf-8")
        archive = Path(temporary) / "package.zip"
        create_archive(report, archive)
        first_digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        create_archive(report, archive)
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == first_digest
        assert verify_archive(archive)["manifest_entries"] == len(entries)
        assert MANIFEST_NAME not in {entry["path"] for entry in entries}
