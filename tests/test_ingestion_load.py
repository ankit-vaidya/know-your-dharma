"""Database-free tests for the load step's change detection.

The database writes in ingestion/load.py are exercised once PostgreSQL is available
(docs/ARCHITECTURE.md, "Pending environment work").
"""

from types import SimpleNamespace

from ingestion.load import LoadReport, _reconcile, compare


def test_compare_lists_only_differences():
    stored = {"text": "क।\nख॥", "source_reference": "2.47"}
    assert compare(stored, {"text": "क।\nख॥", "source_reference": "2.47"}) == {}
    assert compare(stored, {"text": "क।\nग॥", "source_reference": "2.47"}) == {
        "text": {"stored": "क।\nख॥", "incoming": "क।\nग॥"}
    }


def test_reconcile_new_row_is_created():
    report = LoadReport()
    assert _reconcile(report, "verse", "BG.2.47", None, {"speaker": "krishna"}) is True
    assert report.created == {"verse": 1}


def test_reconcile_identical_row_is_unchanged():
    report = LoadReport()
    row = SimpleNamespace(speaker="krishna")
    assert _reconcile(report, "verse", "BG.2.47", row, {"speaker": "krishna"}) is False
    assert report.unchanged == {"verse": 1}
    assert report.flags == []


def test_reconcile_changed_row_is_flagged_and_kept():
    report = LoadReport()
    row = SimpleNamespace(text="corrected by a reviewer")
    assert _reconcile(report, "verse_content", "BG.2.47 mula/sa", row, {"text": "parser output"}) is False
    assert row.text == "corrected by a reviewer"
    (flag,) = report.flags
    assert flag.key == "BG.2.47 mula/sa"
    assert flag.differences == {
        "text": {"stored": "corrected by a reviewer", "incoming": "parser output"}
    }
