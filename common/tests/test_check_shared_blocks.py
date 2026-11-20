"""Tests for common/scripts/check_shared_blocks.py."""

from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_shared_blocks.py"
_spec = importlib.util.spec_from_file_location("check_shared_blocks", SCRIPT)
assert _spec is not None
assert _spec.loader is not None
csb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(csb)

DOC = "# Title\n\nIntro.\n\n## Shared (block)\n\n- one\n- two\n\n### Sub\n\nkept\n\n## Next\n\nother\n"


def test_extract_section_stops_at_same_level_heading():
    section = csb.extract_section(DOC, "## Shared (block")
    assert section == "## Shared (block)\n\n- one\n- two\n\n### Sub\n\nkept\n"


def test_extract_section_missing_returns_none():
    assert csb.extract_section(DOC, "## Absent") is None


def test_main_passes_on_identical_and_fails_on_drift(tmp_path, monkeypatch, capsys):
    a = tmp_path / "a.md"
    b = tmp_path / "b.md"
    a.write_text(DOC, encoding="utf-8")
    b.write_text(DOC.replace("Intro.", "Other intro."), encoding="utf-8")
    monkeypatch.setattr(csb, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(csb, "SHARED_BLOCKS", {"## Shared (block": ("a.md", "b.md")})
    assert csb.main([]) == 0

    b.write_text(DOC.replace("- two", "- three"), encoding="utf-8")
    assert csb.main([]) == 1
    assert "differs between a.md and b.md" in capsys.readouterr().out


def test_main_plumbing_error_on_missing_file(tmp_path, monkeypatch):
    monkeypatch.setattr(csb, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(csb, "SHARED_BLOCKS", {"## Shared (block": ("missing.md",)})
    assert csb.main([]) == 2


def test_repo_shared_blocks_identical():
    assert csb.main([]) == 0
