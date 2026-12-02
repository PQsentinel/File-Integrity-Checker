
import hashlib
import os
import json
import sys
import time
import fnmatch
import logging


# WEEK 1: Calculate the SHA-256 hash of one file
def hash_file(path, logger=None):
    sha256_hash = hashlib.sha256()

    try:
        with open(path, "rb") as file:
            while True:
                chunk = file.read(4096)

                if not chunk:
                    break

                sha256_hash.update(chunk)

        return sha256_hash.hexdigest()

    except OSError as error:
        message = f"Could not read {path}: {error}"

        if logger:
            logger.warning(message)
        else:
            print(message)

        return None


# WEEK 1: Scan and display files in a folder
def scan_folder(folder_path):
    if not os.path.isdir(folder_path):
        print(f"Folder does not exist: {folder_path}")
        return

    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)

        if os.path.isfile(file_path):
            file_hash = hash_file(file_path)

            if file_hash is not None:
                print(f"{filename}: {file_hash}")


# WEEK 3: Check whether a path matches an ignore pattern
def is_ignored(relative_path, ignore_patterns):
    parts = relative_path.replace("\\", "/").split("/")

    for pattern in ignore_patterns:
        if fnmatch.fnmatchcase(relative_path, pattern):
            return True

        if any(fnmatch.fnmatchcase(part, pattern) for part in parts):
            return True

    return False


# WEEK 3: Load ignore patterns from configuration
def load_ignore_patterns(config_path):
    default_patterns = ["*.tmp", ".git"]

    try:
        with open(config_path, "r") as file:
            config = json.load(file)

        if not isinstance(config, dict):
            print("Invalid config format. Using defaults.")
            return default_patterns

        patterns = config.get("ignore_patterns", [])

        if not isinstance(patterns, list) or not all(
            isinstance(pattern, str) for pattern in patterns
        ):
            print("Invalid ignore configuration. Using defaults.")
            return default_patterns

        return list(dict.fromkeys(default_patterns + patterns))

    except FileNotFoundError:
        print("Config file not found. Using default ignore patterns.")
        return default_patterns

    except (OSError, json.JSONDecodeError):
        print("Could not read config. Using default ignore patterns.")
        return default_patterns


# WEEK 2 + WEEK 3: Build a recursive snapshot
def build_snapshot(
    folder_path,
    ignore_patterns=None,
    logger=None,
    previous_snapshot=None
):
    snapshot = {}
    ignore_patterns = ignore_patterns or []
    previous_snapshot = previous_snapshot or {}

    if not os.path.isdir(folder_path):
        print(f"Folder does not exist: {folder_path}")
        return None

    failed_directories = []

    # Handle directories that cannot be accessed
    def handle_walk_error(error):
        message = f"Directory access error: {error}"

        if logger:
            logger.warning(message)
        else:
            print(message)

        if error.filename:
            failed_path = os.path.relpath(
                error.filename, folder_path
            )
            failed_directories.append(failed_path)

    for root, dirs, files in os.walk(
        folder_path,
        onerror=handle_walk_error
    ):

        # Ignore selected directories
        relative_root = os.path.relpath(root, folder_path)

        if relative_root == ".":
            relative_root = ""

        dirs[:] = [
            directory for directory in dirs
            if not is_ignored(
                os.path.join(relative_root, directory),
                ignore_patterns
            )
        ]

        for filename in files:
            file_path = os.path.join(root, filename)

            relative_path = os.path.relpath(
                file_path, folder_path
            ).replace("\\", "/")

            if is_ignored(relative_path, ignore_patterns):
                continue

            file_hash = hash_file(file_path, logger)

            if file_hash is not None:
                snapshot[relative_path] = file_hash

            # Preserve the previous hash after a read failure.
            # A later scan can confirm whether the file disappeared.
            elif relative_path in previous_snapshot:
                snapshot[relative_path] = previous_snapshot[
                    relative_path
                ]

    # Preserve files inside directories that could not be scanned.
    for failed_directory in failed_directories:
        prefix = failed_directory.replace("\\", "/")

        for path, file_hash in previous_snapshot.items():
            if (
                path == prefix
                or path.startswith(prefix + "/")
            ):
                snapshot.setdefault(path, file_hash)

    return snapshot


# WEEK 2: Save the baseline to a JSON file
def save_baseline(snapshot, baseline_path):
    if snapshot is None:
        print("Cannot save baseline: folder scan failed.")
        return

    try:
        with open(baseline_path, "w") as file:
            json.dump(snapshot, file, indent=4)

        print("Baseline saved successfully!")

    except OSError:
        print("Could not save the baseline.")


# WEEK 2: Load the saved baseline
def load_baseline(baseline_path):
    try:
        with open(baseline_path, "r") as file:
            baseline = json.load(file)

        if not isinstance(baseline, dict):
            print("Invalid baseline format.")
            return None

        if not all(
            isinstance(path, str) and isinstance(file_hash, str)
            for path, file_hash in baseline.items()
        ):
            print("Invalid baseline entries.")
            return None

        return baseline

    except (OSError, json.JSONDecodeError):
        print("Could not load the baseline.")
        return None


# WEEK 2: Compare two snapshots
def compare_snapshots(baseline, current):
    baseline_files = set(baseline.keys())
    current_files = set(current.keys())

    added = sorted(current_files - baseline_files)
    deleted = sorted(baseline_files - current_files)

    common_files = baseline_files & current_files

    modified = sorted(
        path for path in common_files
        if baseline[path] != current[path]
    )

    return {
        "added": added,
        "modified": modified,
        "deleted": deleted
    }


# WEEK 2: Display the file integrity report
def check_changes(baseline, current):
    changes = compare_snapshots(baseline, current)

    added = changes["added"]
    modified = changes["modified"]
    deleted = changes["deleted"]

    print("\n===== FILE INTEGRITY REPORT =====")

    print("\nADDED FILES:")
    if added:
        for path in added:
            print(f"+ {path}")
    else:
        print("None")

    print("\nMODIFIED FILES:")
    if modified:
        for path in modified:
            print(f"* {path}")
    else:
        print("None")

    print("\nDELETED FILES:")
    if deleted:
        for path in deleted:
            print(f"- {path}")
    else:
        print("None")

    if not added and not modified and not deleted:
        print("\nNo changes detected.")

    print("\n=================================")


# WEEK 3: Configure structured logging
def setup_logger():
    logger = logging.getLogger("FileWatch")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Close previous handlers before creating a new one
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    handler = logging.FileHandler(
        "filewatch.log",
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    handler.setFormatter(formatter)
    logger.addHandler(handler)

    return logger


# WEEK 3: Record and display detected changes
def report_watch_changes(changes, logger):
    alerts = {
        "added": ("ADDED", "\033[92m"),
        "modified": ("MODIFIED", "\033[93m"),
        "deleted": ("DELETED", "\033[91m")
    }

    reset = "\033[0m"

    for category, (label, color) in alerts.items():
        for path in changes[category]:
            message = f"{label}: {path}"

            logger.warning(message)
            print(f"{color}[ALERT] {message}{reset}")


# WEEK 3: Continuously monitor the folder
def watch_folder(
    folder_path,
    baseline_path,
    config_path,
    interval
):
    logger = setup_logger()

    try:
        ignore_patterns = load_ignore_patterns(config_path)

        baseline = load_baseline(baseline_path)

        if baseline is None:
            print("Cannot start monitoring without a valid baseline.")
            logger.error("Monitoring could not start: invalid baseline.")
            return

        previous_snapshot = build_snapshot(
            folder_path,
            ignore_patterns,
            logger,
            baseline
        )

        if previous_snapshot is None:
            logger.error("Initial folder scan failed.")
            return

        print("\n===== FILE INTEGRITY MONITOR =====")
        print(f"Monitoring folder: {folder_path}")
        print(f"Interval: {interval} seconds")
        print("Press Ctrl+C to stop monitoring.")
        print("==================================\n")

        logger.info("File integrity monitoring started.")

        # Compare the current folder with the saved baseline once.
        initial_changes = compare_snapshots(
            baseline, previous_snapshot
        )

        report_watch_changes(initial_changes, logger)

        try:
            while True:
                time.sleep(interval)

                current_snapshot = build_snapshot(
                    folder_path,
                    ignore_patterns,
                    logger,
                    previous_snapshot
                )

                if current_snapshot is None:
                    logger.error("Folder scan failed. Retrying.")
                    continue

                changes = compare_snapshots(
                    previous_snapshot,
                    current_snapshot
                )

                if any(changes.values()):
                    report_watch_changes(changes, logger)

                previous_snapshot = current_snapshot

        except KeyboardInterrupt:
            print("\nMonitoring stopped safely.")
            logger.info("File integrity monitoring stopped by user.")

    finally:
        # Close the log file handler when monitoring ends.
        for handler in logger.handlers[:]:
            handler.flush()
            logger.removeHandler(handler)
            handler.close()


# COMMAND HANDLER
if __name__ == "__main__":

    folder_path = "test_folder"
    baseline_path = "baseline.json"
    config_path = "config.json"

    if len(sys.argv) < 2:
        print(
            "Usage: python3 hash_checker.py "
            "[scan|baseline|check|watch]"
        )

    elif sys.argv[1] == "scan" and len(sys.argv) == 2:
        scan_folder(folder_path)

    elif sys.argv[1] == "baseline" and len(sys.argv) == 2:
        ignore_patterns = load_ignore_patterns(config_path)

        snapshot = build_snapshot(
            folder_path,
            ignore_patterns
        )

        save_baseline(snapshot, baseline_path)

    elif sys.argv[1] == "check" and len(sys.argv) == 2:
        baseline = load_baseline(baseline_path)

        if baseline is not None:
            ignore_patterns = load_ignore_patterns(config_path)

            current = build_snapshot(
                folder_path,
                ignore_patterns,
                previous_snapshot=baseline
            )

            if current is not None:
                check_changes(baseline, current)

    elif sys.argv[1] == "watch" and len(sys.argv) in (2, 3):
        try:
            interval = float(sys.argv[2]) if len(sys.argv) == 3 else 5

            if interval <= 0:
                raise ValueError

            watch_folder(
                folder_path,
                baseline_path,
                config_path,
                interval
            )

        except ValueError:
            print("Interval must be a positive number.")

    else:
        print("Unknown command or incorrect arguments.")
        print(
            "Available commands: "
            "scan, baseline, check, watch"
        )
