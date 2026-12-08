
from datetime import datetime

from report_generator import (
    parse_log_file,
    classify_event,
    build_report_summary,
    generate_markdown_report,
    generate_html_report,
)


def test_parse_log_file(tmp_path):
    log_file = tmp_path / "filewatch.log"

    log_file.write_text(
        "2026-12-02 14:25:11,038 | WARNING | MODIFIED: file1.txt\n"
        "2026-12-02 14:25:42,005 | INFO | File integrity monitoring stopped by user.\n",
        encoding="utf-8",
    )

    events = parse_log_file(log_file)

    assert len(events) == 2
    assert events[0]["event_type"] == "MODIFIED"
    assert events[0]["message"] == "MODIFIED: file1.txt"
    assert events[1]["event_type"] == "SYSTEM"


def test_ignore_malformed_log_lines(tmp_path):
    log_file = tmp_path / "filewatch.log"

    log_file.write_text(
        "This is not a valid log entry\n"
        "2026-12-02 14:25:11,038 | WARNING | ADDED: new.txt\n",
        encoding="utf-8",
    )

    events = parse_log_file(log_file)

    assert len(events) == 1
    assert events[0]["event_type"] == "ADDED"


def test_classify_permission_error():
    assert classify_event(
        "Could not read secret.txt: Permission denied"
    ) == "ERROR"


def test_build_report_summary():
    events = [
        {"event_type": "ADDED"},
        {"event_type": "MODIFIED"},
        {"event_type": "MODIFIED"},
        {"event_type": "DELETED"},
        {"event_type": "ERROR"},
        {"event_type": "SYSTEM"},
    ]

    summary = build_report_summary(events)

    assert summary["total_events"] == 6
    assert summary["added"] == 1
    assert summary["modified"] == 2
    assert summary["deleted"] == 1
    assert summary["errors"] == 1


def test_generate_markdown_report(tmp_path):
    events = [{
        "timestamp": datetime(2026, 12, 2, 14, 25, 11),
        "level": "WARNING",
        "message": "MODIFIED: file1.txt",
        "event_type": "MODIFIED",
    }]

    output = tmp_path / "report.md"

    result = generate_markdown_report(events, output)

    content = result.read_text(encoding="utf-8")

    assert result.exists()
    assert "# File Integrity Monitoring Report" in content
    assert "MODIFIED: file1.txt" in content


def test_generate_html_report(tmp_path):
    events = [{
        "timestamp": datetime(2026, 12, 2, 14, 25, 11),
        "level": "WARNING",
        "message": "MODIFIED: file1.txt",
        "event_type": "MODIFIED",
    }]

    output = tmp_path / "report.html"

    result = generate_html_report(events, output)

    content = result.read_text(encoding="utf-8")

    assert result.exists()
    assert "<html" in content
    assert "MODIFIED: file1.txt" in content
    assert "Security limitation" in content


def test_parse_missing_log_file(tmp_path):
    events = parse_log_file(tmp_path / "missing.log")

    assert events == []
