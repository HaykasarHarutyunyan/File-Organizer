import os
import shutil
import argparse
from pathlib import Path
import logging
from datetime import datetime

# Default mapping extension => folder name
DEFAULT_MAPPING = {
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff'],
    'Documents': ['.pdf', '.doc', '.docx', '.txt', '.odt', '.rtf', '.ppt', '.pptx', '.xls', '.xlsx'],
    'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2'],
    'Video': ['.mp4', '.mkv', '.avi', '.mov', '.wmv'],
    'Audio': ['.mp3', '.wav', '.flac', '.aac'],
    'Code': ['.py', '.js', '.java', '.c', '.cpp', '.html', '.css', '.json', '.xml']
}

def get_folder_for_extension(ext, mapping):
    ext = ext.lower()
    for folder, extensions in mapping.items():
        if ext in extensions:
            return folder
    return 'Others'

def resolve_name_conflict(dest_path):
    """
    If dest_path exists, add a suffix (_1, _2, ...) before the extension.
    """
    if not dest_path.exists():
        return dest_path

    parent = dest_path.parent
    stem = dest_path.stem
    suffix = dest_path.suffix

    counter = 1
    while True:
        new_name = f"{stem}({counter}){suffix}"
        new_path = parent / new_name
        if not new_path.exists():
            return new_path
        counter += 1

def organize_files(source_dir, dest_dir, mode='move', mapping=None, dry_run=False, log=None):
    source = Path(source_dir)
    destination = Path(dest_dir)
    if not source.exists() or not source.is_dir():
        raise ValueError(f"Source directory '{source}' does not exist or is not a directory.")
    if not destination.exists():
        if not dry_run:
            destination.mkdir(parents=True)
        else:
            log and log.info(f"[Dry run] Would create directory: {destination}")

    if mapping is None:
        mapping = DEFAULT_MAPPING

    total_files = 0
    moved_files = 0
    skipped_files = 0
    errors = 0

    for item in source.iterdir():
        if item.is_file():
            total_files += 1
            ext = item.suffix.lower()
            folder_name = get_folder_for_extension(ext, mapping)
            target_folder = destination / folder_name

            if not target_folder.exists():
                if not dry_run:
                    target_folder.mkdir(parents=True)
                else:
                    log and log.info(f"[Dry run] Would create directory: {target_folder}")

            dest_path = target_folder / item.name
            dest_path = resolve_name_conflict(dest_path)

            try:
                if dry_run:
                    log and log.info(f"[Dry run] Would {mode} '{item}' to '{dest_path}'")
                else:
                    if mode == 'move':
                        shutil.move(str(item), str(dest_path))
                    elif mode == 'copy':
                        shutil.copy2(str(item), str(dest_path))
                    else:
                        log and log.warning(f"Unknown mode '{mode}' - skipping file '{item}'")
                        skipped_files += 1
                        continue

                    log and log.info(f"{mode.capitalize()}d '{item.name}' → '{dest_path}'")
                    moved_files += 1

            except Exception as e:
                errors += 1
                log and log.error(f"Error processing '{item}': {e}")

        else:
            log and log.debug(f"Skipping non-file '{item}'")

    summary = f"Total files: {total_files}, Processed: {moved_files}, Skipped: {skipped_files}, Errors: {errors}"
    log and log.info(summary)
    print(summary)

def setup_logging(log_file=None):
    logger = logging.getLogger('file_organizer')
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    handlers = []

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    handlers.append(console_handler)

    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        handlers.append(file_handler)

    for h in handlers:
        logger.addHandler(h)

    return logger

def parse_args():
    parser = argparse.ArgumentParser(description="Organize files in a directory by file type.")

    parser.add_argument('-s', '--source', required=True, help='Source directory to organize')
    parser.add_argument('-d', '--dest', required=True, help='Destination directory to put organized files')
    parser.add_argument('-m', '--mode', choices=['move', 'copy'], default='move', help='Operation mode: move or copy files (default: move)')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be done without making changes')
    parser.add_argument('--log', help='Path to a log file')
    return parser.parse_args()

def main():
    args = parse_args()
    logger = setup_logging(args.log)
    logger.info(f"Starting file organization: source='{args.source}', dest='{args.dest}', mode='{args.mode}', dry_run={args.dry_run}")

    try:
        organize_files(args.source, args.dest, mode=args.mode, dry_run=args.dry_run, log=logger)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
