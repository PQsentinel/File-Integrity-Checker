# File Integrity Checker 🔐

A Python-based file integrity monitoring tool that uses **SHA-256 hashing** to establish file baselines, detect unauthorized or unexpected changes, and continuously monitor files and directories.

The project was developed as part of my **SkillMe Cybersecurity Virtual Internship**.

**Author:** PQ  
**GitHub:** [PQsentinel](https://github.com/PQsentinel)

**BUILD • SECURE • EVOLVE.**

---

## Features

### Week 1: SHA-256 File Hashing
- Calculates SHA-256 hashes of files.
- Reads files in 4096-byte chunks.
- Scans files in a directory.
- Handles missing or unreadable files.

### Week 2: File Integrity Monitoring
- Creates file integrity baselines.
- Saves and loads baselines using JSON.
- Recursively scans directories and subdirectories.
- Detects added files.
- Detects modified files.
- Detects deleted files.
- Reports when no changes are detected.
- Includes automated tests using pytest.

### Week 3: Continuous File Integrity Monitoring
- Continuously monitors directories at configurable time intervals.
- Detects file creation, modification, and deletion.
- Records events with timestamps.
- Saves monitoring events in `filewatch.log`.
- Supports configurable ignore patterns through `config.json`.
- Handles file permission errors.
- Provides colored terminal alerts.
- Supports clean shutdown using `Ctrl+C`.

### Week 4: Security Dashboard and Reporting
- Provides a web-based dashboard powered by Flask.
- Parses monitoring events from `filewatch.log`.
- Displays total events and file change counts.
- Shows added, modified, and deleted file statistics.
- Displays an event timeline.
- Provides a recent event history table.
- Generates downloadable HTML integrity reports.
- Generates downloadable Markdown integrity reports.

---

## Project Structure

```text
File-Integrity-Checker/
├── dashboard.py
├── hash_checker.py
├── report_generator.py
├── requirements.txt
├── baseline.json
├── config.json
├── filewatch.log
├── reports/
├── test_folder/
├── tests/
│   ├── test_hash_checker.py
│   └── test_reports.py
├── .gitignore
└── README.md
```

`filewatch.log` and the `reports/` directory are generated during monitoring and reporting.

---

## Requirements

- Python 3
- Flask
- pytest (for automated testing)

The file integrity checker uses Python standard libraries, including:

- `hashlib`
- `os`
- `json`
- `sys`
- `time`
- `fnmatch`
- `logging`

The dashboard uses Flask and Python's built-in functionality for processing monitoring events.

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/PQsentinel/File-Integrity-Checker.git
cd File-Integrity-Checker
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

---

## Usage

The application monitors the `test_folder` directory by default.

### 1. Scan files

```bash
python3 hash_checker.py scan
```

Displays SHA-256 hashes of files in the monitored directory.

### 2. Create a baseline

```bash
python3 hash_checker.py baseline
```

Creates or updates `baseline.json`, storing the SHA-256 hashes of files in the monitored directory and its subdirectories.

### 3. Check for changes

```bash
python3 hash_checker.py check
```

Compares the current directory snapshot against the saved baseline and reports:

- Added files
- Modified files
- Deleted files

### 4. Start continuous monitoring

```bash
python3 hash_checker.py watch 5
```

Starts continuous monitoring with a five-second scanning interval.

You can change the interval:

```bash
python3 hash_checker.py watch 10
```

Press `Ctrl+C` to stop monitoring safely.

---

## Security Dashboard

The Week 4 dashboard provides a web interface for viewing file integrity monitoring events.

### Start the dashboard

```bash
python dashboard.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

The dashboard provides:

- Total monitoring event count.
- Added, modified, and deleted file counts.
- File change overview.
- Event timeline.
- Recent event history.
- Downloadable HTML and Markdown reports.

The dashboard reads existing events from `filewatch.log`. Start the file monitoring process first to generate new events.

---

## Configuration

The application uses `config.json` to define file and directory patterns that should be ignored.

Example:

```json
{
    "ignore_patterns": [
        "*.tmp",
        ".git",
        "__pycache__",
        "*.pyc"
    ]
}
```

Examples:

- `*.tmp` ignores temporary files.
- `.git` ignores Git metadata directories.
- `__pycache__` ignores Python cache directories.
- `*.pyc` ignores compiled Python files.

Additional patterns can be added to the configuration file.

---

## Logging and Alerts

During continuous monitoring, detected changes are displayed as colored terminal alerts.

The application records monitoring events in `filewatch.log`, including:

- Monitoring start and stop events.
- Added files.
- Modified files.
- Deleted files.
- File access and permission errors.

Log entries include timestamps and severity levels.

The Week 4 report generator parses these records to produce HTML and Markdown reports.

---

## Running Automated Tests

Run the test suite using:

```bash
python -m pytest -v
```

The project currently contains **16 automated tests** covering:

- SHA-256 snapshot creation.
- Recursive directory scanning.
- Added file detection.
- Modified file detection.
- Deleted file detection.
- Baseline saving and loading.
- Ignore pattern validation.
- File disappearance during scanning.
- Log parsing.
- Malformed log entry handling.
- Permission error classification.
- Event summary generation.
- HTML report generation.
- Markdown report generation.

---

## Security Limitations and Mitigations

Although this project demonstrates important file integrity monitoring concepts, it has limitations.

### 1. Baseline Tampering

**Limitation:** An attacker with sufficient access could modify both monitored files and the stored `baseline.json` file, potentially hiding unauthorized changes.

**Mitigation:** Store baselines in a restricted location, apply appropriate file permissions, and consider digitally signing baselines or storing trusted copies remotely.

### 2. Log File Tampering

**Limitation:** An attacker with write access could modify or delete `filewatch.log`, affecting the accuracy of dashboard events and generated reports.

**Mitigation:** Restrict write permissions, use centralized remote logging, and consider protected or append-only log storage.

### 3. Polling Delays

**Limitation:** The monitoring process checks files at configured intervals. Changes occurring between scans may not be observed in real time.

**Mitigation:** Reduce the scanning interval or integrate operating-system file monitoring mechanisms for faster event detection.

### 4. Local Monitoring Scope

**Limitation:** The tool monitors configured directories on the machine where it runs. It does not provide centralized enterprise-wide monitoring.

**Mitigation:** Extend the project with centralized log collection and remote monitoring capabilities.

### 5. Reports Depend on Log Integrity

**Limitation:** Generated reports reflect the available log records. They cannot independently prove that the logs are complete or untampered.

**Mitigation:** Protect log storage, implement log integrity verification, and retain trusted copies of monitoring records.

---

## Screenshots and Demonstration

### File Integrity Dashboard

![Dashboard](screenshots/dashboard.png)

### File Monitoring

![File monitoring terminal](screenshots/monitoring.png)

### Generated Integrity Report

![Integrity report](screenshots/report.png)

---

## Ethical and Legal Notice

This project is intended for educational and defensive cybersecurity purposes.

Only use this tool to monitor files and directories that you own or have explicit permission to access.

Do not use it to inspect or monitor systems without authorization.

---

## Author

**PQ | PQSentinel**

GitHub: [https://github.com/PQsentinel](https://github.com/PQsentinel)

**BUILD • SECURE • EVOLVE.**