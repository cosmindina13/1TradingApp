"""Tests for the PENDING section worklist.

The worklist exists so that evidence already promoted into
`reports/07-09am.html` is never proposed for the HTML a second time. These
tests pin the three properties that make it safe to act on:

  * a section already in the HTML is classified PROMOTED, not PENDING;
  * a section that is not in the HTML stays PENDING and is written out;
  * a section nobody classified is UNKNOWN and FAILS the check, because an
    unclassified block is not a decision the reader can safely make.

No database, no real reports: a synthetic HTML and synthetic report files are
enough to exercise every classification path.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "render_pending_sections.py"


def _load():
    spec = importlib.util.spec_from_file_location("rps", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


m = _load()


HTML_SAMPLE = """# report

## 1. Where both happen

| a | b |
|---|---|
| 1 | 2 |
"""

SOH_SAMPLE = """# start of hour

## Verdict at a glance

| v | n |
|---|---|
| x | 17 |

## 6. Per-day raw rows

| d | v |
|---|---|
| 2026-08-10 | 3 |
"""


@pytest.fixture
def wired(tmp_path, monkeypatch):
    """A module whose HTML and reports are synthetic and self-consistent."""
    rep = tmp_path / "reports"
    rep.mkdir()
    html = rep / "07-09am.md"
    html.write_text(HTML_SAMPLE, encoding="utf-8")

    (tmp_path / "report_start_of_hour.md").write_text(SOH_SAMPLE, encoding="utf-8")

    monkeypatch.setattr(m, "HERE", tmp_path)
    monkeypatch.setattr(m, "REPORTS", rep)
    monkeypatch.setattr(m, "HTML_MD", html)
    monkeypatch.setattr(m, "OUTDIR", rep / "sections")
    monkeypatch.setattr(m, "REPORT_SOURCES", {
        "report_start_of_hour.md": ("scan_start_of_hour.py",
                                    "findings/start_of_hour.json",
                                    "render_start_of_hour_report.py"),
    })
    return tmp_path


# -------------------------------------------------------------- splitting

class TestSplitSections:
    def test_sections_are_split_in_order(self):
        _, secs = m.split_sections(SOH_SAMPLE)
        assert [h for h, _ in secs] == ["Verdict at a glance", "6. Per-day raw rows"]

    def test_preamble_is_not_a_section(self):
        pre, secs = m.split_sections(SOH_SAMPLE)
        assert "start of hour" in pre
        assert len(secs) == 2

    def test_report_with_no_sections_yields_none(self):
        _, secs = m.split_sections("# only prose\n")
        assert secs == []


# ------------------------------------------------------------ attribution

class TestIdentity:
    @pytest.mark.parametrize("title", [
        "Verdict at a glance",
        "6. Per-day raw rows",
        "1. Coverage",
        "Method and denominators",
        "6. Limits",
    ])
    def test_known_sections_resolve(self, title):
        assert m.ident_key(title) is not None

    def test_promoted_titles_are_marked_promoted(self):
        assert m.IDENTS[m.ident_key("1. Where both happen")] == "PROMOTED"

    def test_unpromoted_titles_are_marked_pending(self):
        assert m.IDENTS[m.ident_key("Verdict at a glance")] == "PENDING"

    def test_longest_match_wins(self):
        # "2. Tolerance ladder, all six anchors" must not fall through to "2."
        assert "all six anchors" in m.ident_key("2. Tolerance ladder, all six anchors")

    def test_unknown_title_has_no_key(self):
        assert m.ident_key("Something nobody registered") is None

    def test_normalisation_ignores_dash_style(self):
        # an en dash and an em dash must classify the same
        assert m.ident_key("4. Half measure — volume spike") == \
               m.ident_key("4. Half measure - volume spike")


# --------------------------------------------------------------- build

class TestBuild:
    def test_pending_section_is_reported_pending(self, wired):
        doc, problems = m.build()
        by = {e["title"]: e for e in doc["sections"]}
        assert by["Verdict at a glance"]["status"] == "PENDING"
        assert by["6. Per-day raw rows"]["status"] == "PENDING"
        assert not problems

    def test_pending_is_numbered_first(self, wired):
        doc, _ = m.build()
        assert doc["sections"][0]["status"] in ("PENDING", "PARTIAL")

    def test_rows_already_in_html_are_counted(self, wired):
        doc, _ = m.build()
        by = {e["title"]: e for e in doc["sections"]}
        # the HTML sample's "| 1 | 2 |" row is absent from SOH_SAMPLE
        assert by["Verdict at a glance"]["rows"] == 1
        assert by["Verdict at a glance"]["rows_in_html"] == 0

    def test_a_section_whose_rows_are_all_in_html_becomes_promoted(self, wired):
        # a report section that is byte-identical to HTML content is not a
        # candidate for promotion a second time
        (wired / "report_start_of_hour.md").write_text(
            "# t\n\n## Verdict at a glance\n\n| a | b |\n|---|---|\n| 1 | 2 |\n",
            encoding="utf-8")
        doc, _ = m.build()
        by = {e["title"]: e for e in doc["sections"]}
        assert by["Verdict at a glance"]["status"] == "PROMOTED"

    def test_partially_present_section_is_partial(self, wired):
        mixed = ("# t\n\n## Verdict at a glance\n\n| v | n |\n|---|---|\n"
                 "| x | 17 |\n| 1 | 2 |\n")
        (wired / "report_start_of_hour.md").write_text(mixed, encoding="utf-8")
        doc, _ = m.build()
        by = {e["title"]: e for e in doc["sections"]}
        assert by["Verdict at a glance"]["status"] == "PARTIAL"
        assert by["Verdict at a glance"]["rows_in_html"] == 1

    def test_unclassified_section_is_a_problem(self, wired):
        (wired / "report_start_of_hour.md").write_text(
            "# t\n\n## Nobody Registered This\n\nbody\n", encoding="utf-8")
        doc, problems = m.build()
        assert problems
        assert "UNKNOWN" in problems[0]
        assert any(e["status"] == "UNKNOWN" for e in doc["sections"])

    def test_missing_report_is_a_problem(self, wired):
        m.REPORT_SOURCES["report_missing.md"] = ("x.py", "y", "z")
        doc, problems = m.build()
        assert any("missing" in p for p in problems)

    def test_missing_html_is_reported_not_crashed(self, wired):
        (wired / "reports" / "07-09am.md").unlink()
        doc, problems = m.build()
        assert doc["sections"] == []
        assert problems

    def test_report_with_no_sections_becomes_one_block(self, wired):
        (wired / "report_start_of_hour.md").write_text(
            "# t\n\njust prose, no headings\n", encoding="utf-8")
        doc, problems = m.build()
        assert len(doc["sections"]) == 1
        assert doc["sections"][0]["title"].endswith("(whole report)")


# ---------------------------------------------------------------- write

class TestWrite:
    def test_pending_files_are_written_and_promoted_are_demoted(self, wired):
        # give the fixture one genuinely promoted section, otherwise there is
        # nothing to demote and the assertion tests nothing
        (wired / "report_start_of_hour.md").write_text(
            "# t\n\n## Verdict at a glance\n\n| v | n |\n|---|---|\n| x | 17 |\n\n"
            "## 6. Per-day raw rows\n\n| a | b |\n|---|---|\n| 1 | 2 |\n",
            encoding="utf-8")
        doc, _ = m.build()
        m.write(doc)
        names = {p.name for p in (wired / "reports" / "sections").glob("*.md")}
        pdir = wired / "reports" / "sections" / m.PROMOTED_DIR
        assert names, "expected pending files"
        # the second section's only data row IS in the HTML -> PROMOTED
        assert pdir.exists(), "expected a promoted appendix"
        demoted = "\n".join(p.read_text(encoding="utf-8") for p in pdir.glob("*.md"))
        assert "ALREADY IN" in demoted
        # and it must NOT also sit in the pending worklist
        pending = "\n".join(
            p.read_text(encoding="utf-8")
            for p in (wired / "reports" / "sections").glob("*.md"))
        assert "Per-day raw rows" not in pending

    def test_manifest_records_status_counts_and_filenames(self, wired):
        doc, _ = m.build()
        m.write(doc)
        man = json.loads(
            (wired / "reports" / "sections" / "_manifest.json").read_text(encoding="utf-8"))
        assert set(man["counts"]) == {"PENDING", "PARTIAL", "PROMOTED", "UNKNOWN"}
        for s in man["sections"]:
            assert s["file"], "manifest must record the generated filename"
            assert s["status"] in man["counts"]

    def test_pending_file_names_carry_number_and_source(self, wired):
        doc, _ = m.build()
        m.write(doc)
        for p in (wired / "reports" / "sections").glob("*.md"):
            assert p.name[0:2].isdigit()
            assert p.name[2] == "_"

    def test_stale_pending_files_are_removed(self, wired):
        doc, _ = m.build()
        m.write(doc)
        stale = wired / "reports" / "sections" / "99_orphan_section.md"
        stale.write_text("stale", encoding="utf-8")
        m.write(doc)
        assert not stale.exists()

    def test_partial_file_states_it_is_partial(self, wired):
        (wired / "report_start_of_hour.md").write_text(
            "# t\n\n## Verdict at a glance\n\n| v | n |\n|---|---|\n| x | 17 |\n| 1 | 2 |\n",
            encoding="utf-8")
        doc, _ = m.build()
        m.write(doc)
        text = "\n".join(
            p.read_text(encoding="utf-8")
            for p in (wired / "reports" / "sections").glob("*.md"))
        assert "PARTIAL" in text

    def test_pending_file_records_evidence_and_regeneration(self, wired):
        doc, _ = m.build()
        m.write(doc)
        text = "\n".join(
            p.read_text(encoding="utf-8")
            for p in (wired / "reports" / "sections").glob("*.md"))
        assert "**Produced by:**" in text
        assert "**Evidence:**" in text
        assert "**Regenerate:**" in text


# ------------------------------------------------- table row extraction
#
# Every one of these cases produced a WRONG answer at some point, and each
# wrong answer silently changed a PENDING/PARTIAL/PROMOTED verdict. They are
# regression tests for the classification itself, not for a helper.

class TestRowExtraction:
    def test_header_and_separator_are_not_data(self):
        rows = m._rows(["| v | n |", "|---|---|", "| a | b |"])
        assert rows == ["| a | b |"]

    def test_alignment_colon_does_not_resurrect_the_separator(self):
        # "|---|---:|" contains ':', so a naive set(line) <= set("|- ")
        # test says False and the separator is counted as data. It then
        # "matched" any other table in the HTML and faked overlap.
        assert m._rows(["|---|---:|", "| a | b |"]) == ["| a | b |"]

    def test_left_aligned_separator_also_rejected(self):
        assert m._rows(["|---|:---:|", "| a | b |"]) == ["| a | b |"]

    def test_two_tables_each_keep_their_own_header(self):
        rows = m._rows(["| v | n |", "|---|---:|", "| a | b |", "| c | 1 |",
                        "", "| p | q |", "|---|:---:|", "| d | e |"])
        assert rows == ["| a | b |", "| c | 1 |", "| d | e |"]

    def test_header_only_table_has_no_data_rows(self):
        assert m._rows(["| a | b |", "|---|---|"]) == []

    def test_lone_pipe_row_is_treated_as_a_header(self):
        # "| a | b |" alone is a header, not a measurement
        assert m._rows(["| a | b |"]) == []

    def test_prose_before_a_table_does_not_consume_its_header(self):
        rows = m._rows(["just prose", "| x | y |", "|---|---|", "| z | 1 |"])
        assert rows == ["| z | 1 |"]

    def test_pipe_rows_without_any_separator_are_not_a_table(self):
        # prose that merely contains pipes must not report measurements, or it
        # fabricates overlap against any table in the HTML
        assert m._rows(["| a | b |", "| c | d |"]) == []
        assert m._rows(["| a | b |"]) == []

    def test_row_counts_feed_the_verdict_not_just_the_display(self):
        # a section whose only rows are separators must not look 'promoted'
        # just because the HTML contains a separator too
        assert m._rows(["|---|---:|"]) == []
