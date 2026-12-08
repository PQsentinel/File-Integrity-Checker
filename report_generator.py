
import argparse
import html
import re
from collections import Counter
from datetime import datetime
from pathlib import Path


LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2} "
    r"\d{2}:\d{2}:\d{2},\d{3}) \| "
    r"(?P<level>[A-Z]+) \| (?P<message>.*)$"
)

CHANGE_TYPES = ("ADDED", "MODIFIED", "DELETED")


def classify_event(message):
    for event_type in CHANGE_TYPES:
        if message.startswith(f"{event_type}:"):
            return event_type

    if "Could not read" in message or "Permission denied" in message:
        return "ERROR"

    if "monitoring started" in message.lower():
        return "SYSTEM"

    if "monitoring stopped" in message.lower():
        return "SYSTEM"

    return "OTHER"


def parse_log_file(log_path="filewatch.log"):
    """Parse filewatch.log into structured security events."""
    log_path = Path(log_path)
    events = []

    if not log_path.exists():
        return events

    with log_path.open("r", encoding="utf-8", errors="replace") as log_file:
        for line in log_file:
            match = LOG_PATTERN.match(line.strip())

            if not match:
                continue

            data = match.groupdict()

            try:
                timestamp = datetime.strptime(
                    data["timestamp"], "%Y-%m-%d %H:%M:%S,%f"
                )
            except ValueError:
                continue

            message = data["message"]

            events.append({
                "timestamp": timestamp,
                "level": data["level"],
                "message": message,
                "event_type": classify_event(message),
            })

    return events


def build_report_summary(events):
    counts = Counter(
        event["event_type"]
        for event in events
        if event["event_type"] in CHANGE_TYPES
    )

    return {
        "total_events": len(events),
        "added": counts["ADDED"],
        "modified": counts["MODIFIED"],
        "deleted": counts["DELETED"],
        "errors": sum(
            event["event_type"] == "ERROR" for event in events
        ),
    }


def generate_markdown_report(events, output_path):
    summary = build_report_summary(events)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# File Integrity Monitoring Report",
        "",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## Summary",
        "",
        f"- Total log events: {summary['total_events']}",
        f"- Files added: {summary['added']}",
        f"- Files modified: {summary['modified']}",
        f"- Files deleted: {summary['deleted']}",
        f"- Read/permission errors: {summary['errors']}",
        "",
        "## Event History",
        "",
        "| Timestamp | Type | Details |",
        "|---|---|---|",
    ]

    for event in reversed(events):
        timestamp = event["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        message = event["message"].replace("|", "\\|")
        lines.append(
            f"| {timestamp} | {event['event_type']} | {message} |"
        )

    lines.extend([
        "",
        "## Security Note",
        "",
        "This report summarizes events recorded in filewatch.log. "
        "It does not prove that the monitored system or log file "
        "has not been tampered with.",
        "",
    ])

    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def generate_html_report(events, output_path):
    summary = build_report_summary(events)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = []

    for event in reversed(events):
        timestamp = event["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        rows.append(
            "<tr>"
            f"<td>{html.escape(timestamp)}</td>"
            f"<td>{html.escape(event['event_type'])}</td>"
            f"<td>{html.escape(event['level'])}</td>"
            f"<td>{html.escape(event['message'])}</td>"
            "</tr>"
        )

    table_rows = "\n".join(rows) or (
        '<tr><td colspan="4">No events recorded.</td></tr>'
    )

    document = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>File Integrity Monitoring Report</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 35px; background: #f4f6f9; color: #202938; }}
h1, h2 {{ color: #17365d; }}
.cards {{ display: flex; flex-wrap: wrap; gap: 15px; }}
.card {{ background: white; padding: 18px; border-radius: 8px; min-width: 130px; box-shadow: 0 2px 6px #0001; }}
.number {{ font-size: 28px; font-weight: bold; }}
table {{ width: 100%; border-collapse: collapse; background: white; margin-top: 20px; }}
th, td {{ text-align: left; padding: 12px; border-bottom: 1px solid #ddd; }}
th {{ background: #17365d; color: white; }}
.note {{ margin-top: 25px; padding: 15px; background: #fff4d6; border-radius: 6px; }}
</style>
</head>
<body>
<h1>File Integrity Monitoring Report</h1>
<p>Generated: {html.escape(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}</p>

<div class="cards">
<div class="card">Total events<div class="number">{summary['total_events']}</div></div>
<div class="card">Added<div class="number">{summary['added']}</div></div>
<div class="card">Modified<div class="number">{summary['modified']}</div></div>
<div class="card">Deleted<div class="number">{summary['deleted']}</div></div>
<div class="card">Errors<div class="number">{summary['errors']}</div></div>
</div>

<h2>Event History</h2>
<table>
<thead>
<tr><th>Timestamp</th><th>Type</th><th>Level</th><th>Details</th></tr>
</thead>
<tbody>
{table_rows}
</tbody>
</table>

<div class="note">
<strong>Security limitation:</strong> This report summarizes recorded log events.
It does not prove that the monitored system or log file has not been tampered with.
</div>
</body>
</html>
"""

    output_path.write_text(document, encoding="utf-8")
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Generate a file integrity monitoring report."
    )
    parser.add_argument(
        "--format",
        choices=["html", "md"],
        default="html",
        help="Report format (default: html)",
    )
    parser.add_argument(
        "--log",
        default="filewatch.log",
        help="Path to the monitoring log",
    )
    parser.add_argument(
        "--output",
        help="Optional output file path",
    )

    args = parser.parse_args()
    events = parse_log_file(args.log)

    extension = "html" if args.format == "html" else "md"
    output_path = args.output or (
        f"reports/integrity_report_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.{extension}"
    )

    if args.format == "html":
        result = generate_html_report(events, output_path)
    else:
        result = generate_markdown_report(events, output_path)

    print(f"Report generated successfully: {result}")
    print(f"Events included: {len(events)}")


if __name__ == "__main__":
    main()
