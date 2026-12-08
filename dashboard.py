
from collections import Counter
from pathlib import Path
from flask import Flask, render_template_string, send_file, abort

from report_generator import (
    parse_log_file,
    build_report_summary,
    generate_html_report,
    generate_markdown_report,
)

app = Flask(__name__)

LOG_FILE = Path("filewatch.log")

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>FileWatch Security Dashboard</title>
    <style>
        * { box-sizing: border-box; }
        body {
            margin: 0;
            padding: 30px;
            background: #101827;
            color: #e5e7eb;
            font-family: Arial, sans-serif;
        }
        .container { max-width: 1200px; margin: auto; }
        h1 { color: #60a5fa; }
        .subtitle { color: #9ca3af; }
        .cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
            gap: 15px;
            margin: 25px 0;
        }
        .card, .panel {
            background: #1e293b;
            border: 1px solid #334155;
            border-radius: 10px;
            padding: 20px;
        }
        .card h2 { font-size: 30px; margin: 10px 0 0; }
        .card p { color: #9ca3af; margin: 0; }
        .blue { color: #60a5fa; }
        .green { color: #4ade80; }
        .yellow { color: #facc15; }
        .red { color: #f87171; }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .bar-row { margin: 18px 0; }
        .bar-label {
            display: flex;
            justify-content: space-between;
            margin-bottom: 7px;
        }
        .bar-bg {
            background: #334155;
            height: 13px;
            border-radius: 10px;
            overflow: hidden;
        }
        .bar {
            height: 100%;
            border-radius: 10px;
        }
        .bar-added { background: #4ade80; }
        .bar-modified { background: #facc15; }
        .bar-deleted { background: #f87171; }
        .bar-other { background: #60a5fa; }
        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
        }
        th, td {
            padding: 12px;
            border-bottom: 1px solid #334155;
            text-align: left;
            overflow-wrap: anywhere;
        }
        th { color: #93c5fd; }
        .table-wrap { overflow-x: auto; }
        .actions { display: flex; gap: 12px; flex-wrap: wrap; }
        .button {
            display: inline-block;
            background: #2563eb;
            color: white;
            padding: 12px 17px;
            border-radius: 7px;
            text-decoration: none;
            margin-top: 10px;
        }
        .button:hover { background: #1d4ed8; }
        .timeline-item {
            border-left: 3px solid #60a5fa;
            padding: 8px 15px;
            margin: 12px 0;
            background: #172337;
        }
        .muted { color: #9ca3af; }
        footer { margin-top: 35px; color: #9ca3af; font-size: 13px; }
        @media(max-width: 600px) {
            body { padding: 15px; }
            th, td { padding: 8px; }
        }
    </style>
</head>
<body>
<div class="container">

    <h1>🔐 FileWatch Security Dashboard</h1>
    <p class="subtitle">File Integrity Monitoring | PQSentinel</p>

    <div class="cards">
        <div class="card">
            <p>Total log events</p>
            <h2 class="blue">{{ summary.total_events }}</h2>
        </div>
        <div class="card">
            <p>Files added</p>
            <h2 class="green">{{ summary.added }}</h2>
        </div>
        <div class="card">
            <p>Files modified</p>
            <h2 class="yellow">{{ summary.modified }}</h2>
        </div>
        <div class="card">
            <p>Files deleted</p>
            <h2 class="red">{{ summary.deleted }}</h2>
        </div>
        <div class="card">
            <p>Read errors</p>
            <h2 class="blue">{{ summary.errors }}</h2>
        </div>
    </div>

    <div class="grid">
        <section class="panel">
            <h3>📊 File Change Overview</h3>

            {% for item in changes %}
            <div class="bar-row">
                <div class="bar-label">
                    <span>{{ item.name }}</span>
                    <strong>{{ item.count }}</strong>
                </div>
                <div class="bar-bg">
                    <div class="bar {{ item.css }}"
                         style="width: {{ item.width }}%"></div>
                </div>
            </div>
            {% endfor %}
        </section>

        <section class="panel">
            <h3>🕒 Event Timeline</h3>

            {% if timeline %}
                {% for item in timeline %}
                <div class="timeline-item">
                    <strong>{{ item.hour }}</strong>
                    <div class="muted">
                        {{ item.description }}
                    </div>
                </div>
                {% endfor %}
            {% else %}
                <p class="muted">No timeline events available.</p>
            {% endif %}
        </section>
    </div>

    <section class="panel">
        <h3>📋 Recent Event History</h3>

        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>Timestamp</th>
                        <th>Event</th>
                        <th>Level</th>
                        <th>Details</th>
                    </tr>
                </thead>
                <tbody>
                    {% for event in recent_events %}
                    <tr>
                        <td>{{ event.timestamp.strftime("%Y-%m-%d %H:%M:%S") }}</td>
                        <td>{{ event.event_type }}</td>
                        <td>{{ event.level }}</td>
                        <td>{{ event.message }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </section>

    <section class="panel" style="margin-top:20px">
        <h3>📄 Generate Integrity Report</h3>
        <p class="muted">Download a report of recorded monitoring events.</p>

        <div class="actions">
            <a class="button" href="/report/md">Download Markdown Report</a>
            <a class="button" href="/report/html">Download HTML Report</a>
            <a class="button" href="/">Refresh Dashboard</a>
        </div>
    </section>

    <footer>
        FileWatch is a learning project. Dashboard results depend on
        the integrity and completeness of the underlying log file.
    </footer>

</div>
</body>
</html>
"""


@app.route("/")
def dashboard():
    if not LOG_FILE.exists():
        return "filewatch.log not found. Start the file monitor first.", 404

    events = parse_log_file(LOG_FILE)
    summary = build_report_summary(events)

    changes = [
        {
            "name": "Added",
            "count": summary["added"],
            "css": "bar-added",
        },
        {
            "name": "Modified",
            "count": summary["modified"],
            "css": "bar-modified",
        },
        {
            "name": "Deleted",
            "count": summary["deleted"],
            "css": "bar-deleted",
        },
    ]

    maximum = max([item["count"] for item in changes] + [1])

    for item in changes:
        item["width"] = round(item["count"] / maximum * 100, 1)

    hourly_events = {}

    for event in events:
        if event["event_type"] not in ("ADDED", "MODIFIED", "DELETED"):
            continue

        hour = event["timestamp"].strftime("%Y-%m-%d %H:00")
        hourly_events.setdefault(hour, Counter())
        hourly_events[hour][event["event_type"]] += 1

    timeline = []

    for hour, counts in sorted(hourly_events.items(), reverse=True)[:12]:
        description = " | ".join(
            f"{event_type}: {count}"
            for event_type, count in sorted(counts.items())
        )
        timeline.append({
            "hour": hour,
            "description": description,
        })

    recent_events = sorted(
        events,
        key=lambda event: event["timestamp"],
        reverse=True,
    )[:50]

    return render_template_string(
        HTML_PAGE,
        summary=summary,
        changes=changes,
        timeline=timeline,
        recent_events=recent_events,
    )


@app.route("/report/<report_format>")
def download_report(report_format):
    events = parse_log_file(LOG_FILE)

    if report_format == "md":
        report = generate_markdown_report(
            events,
            "reports/dashboard_integrity_report.md",
        )
        return send_file(
            report,
            as_attachment=True,
            download_name="filewatch_integrity_report.md",
        )

    if report_format == "html":
        report = generate_html_report(
            events,
            "reports/dashboard_integrity_report.html",
        )
        return send_file(
            report,
            as_attachment=True,
            download_name="filewatch_integrity_report.html",
        )

    abort(404)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
