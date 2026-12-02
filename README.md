# File Integrity Checker

A Python-based security tool that uses SHA-256 hashing to monitor file integrity, create file baselines, and detect unauthorized or unexpected file changes.

This project was developed as part of my SkillMe Cybersecurity Virtual Internship.

## Features

### Week 1: SHA-256 File Hashing
- Calculates SHA-256 hashes of files.
- Reads files in 4096-byte chunks.
- Scans files in a directory.
- Handles missing or unreadable files.

### Week 2: File Integrity Monitoring
- Creates a baseline of file hashes.
- Saves and loads baselines using JSON.
- Recursively scans directories and subdirectories.
- Detects added files.
- Detects modified files.
- Detects deleted files.
- Reports when no changes are detected.
- Includes automated tests using pytest.

### Week 3: Continuous File Integrity Monitoring
- Continuously monitors a directory at configurable time intervals.
- Detects file creation, modification, and deletion.
- Records detected changes with timestamps using Python's logging module.
- Saves monitoring events in `filewatch.log`.
- Supports configurable ignore patterns through `config.json`.
- Handles file permission errors without stopping the monitoring process.
- Provides colored terminal alerts for detected changes.
- Supports clean shutdown using `Ctrl+C`.

## Project Structure

```text
File-Integrity-Checker/
├── hash_checker.py
├── baseline.json
├── config.json
├── filewatch.log          # Generated during monitoring
├── test_folder/
├── tests/
│   └── test_hash_checker.py
├── .gitignore
└── README.md
```

## Requirements

- Python 3
- pytest (for automated testing)

The application uses Python standard libraries:
- hashlib
- os
- json
- sys
- time
- fnmatch
- logging

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/PQsentinel/File-Integrity-Checker.git
cd File-Integrity-Checker
```

### 2. Install pytest

```bash
sudo apt install python3-pytest
```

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

If no changes are detected, it reports that the directory remains unchanged.

### 4. Start continuous monitoring

```bash
python3 hash_checker.py watch 5
```

Starts continuous monitoring with a five-second scanning interval.

You can change the interval:

```bash
python3 hash_checker.py watch 10
```

This monitors the directory every ten seconds.

Press `Ctrl+C` to stop monitoring safely.

## Configuration

The application uses `config.json` to define file and directory patterns that should be ignored during scanning and monitoring.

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

## Logging and Alerts

During continuous monitoring, detected changes are displayed as colored terminal alerts.

The application also records monitoring events in `filewatch.log`, including:

- Monitoring start and stop events.
- Added files.
- Modified files.
- Deleted files.
- File access and permission errors.

Log entries include timestamps and severity levels.

## Running Automated Tests

Run the test suite using:

```bash
python3 -m pytest -v
```

The current test suite contains seven tests covering:

1. Snapshot creation and hash calculation.
2. Recursive scanning of subdirectories.
3. Added file detection.
4. Deleted file detection.
5. Modified file detection.
6. Unchanged file detection.
7. Baseline saving and loading.

## How It Works

The tool reads files in binary mode and calculates their SHA-256 hashes.

During baseline creation, file paths and their hashes are stored in a JSON file.

During integrity checks, the current snapshot is compared against the saved baseline using Python dictionaries and sets.

For continuous monitoring, the application repeatedly scans the directory at the specified interval and compares each new snapshot against the previous one.

When a change is detected, the application displays a terminal alert and records the event in its log file.

## Ethical and Legal Notice

Only use this tool to monitor files and directories that you own or have explicit permission to access.

Do not use it to inspect or monitor systems without authorization.

## Author

**PQ**

GitHub: https://github.com/PQsentinel

**BUILD • SECURE • EVOLVE.**
