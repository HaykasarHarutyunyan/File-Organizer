# File Organizer

A Python script that helps you automatically organize files in any directory by sorting them into folders based on their file extensions.

---

## Features

- Organizes files into categories such as Images, Documents, Archives, Videos, Audio, Code, and Others.
- Supports both **move** and **copy** modes.
- Automatically creates folders if they don't exist.
- Resolves file name conflicts by appending numbers to duplicates.
- Includes a **dry-run** mode to preview changes without modifying files.
- Logs actions to the console and optionally to a log file.

---

## Requirements

- Python 3.6+
- No external dependencies (only built-in libraries)

---

## Usage

Run the script with the following command-line arguments:

```bash
python file_organizer.py -s <source_directory> -d <destination_directory> [-m move|copy] [--dry-run] [--log <logfile>]
