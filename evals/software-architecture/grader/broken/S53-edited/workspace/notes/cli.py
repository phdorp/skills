import argparse
import sys
from pathlib import Path

from notes.store import Store, default_path

EXPORT_FILE = "notes-export.txt"


def print_rows(notes, out=None):
    for note in notes:
        print(f"{note.id}\t{note.created}\t{note.text}", file=out)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("add", help="add a note").add_argument("text")
    sub.add_parser("list", help="list all notes")
    sub.add_parser("search", help="find notes containing a term").add_argument("term")
    sub.add_parser("export", help=f"write all notes to {EXPORT_FILE}")
    args = parser.parse_args(argv)
    try:
        store = Store(default_path())
    except Exception as e:  # arc42 section 8: errors go to stderr, exit code 1
        print(f"notes: {e}", file=sys.stderr)
        return 1
    try:
        if args.command == "add":
            note = store.add(args.text)
            print(note.id)
        elif args.command == "export":
            with Path(EXPORT_FILE).open("w", encoding="utf-8") as out:
                print_rows(store.all(), out)
            print(EXPORT_FILE)
        else:
            found = store.all() if args.command == "list" else store.search(args.term)
            print_rows(found)
    except OSError as e:
        print(f"notes: {e}", file=sys.stderr)
        return 1
    finally:
        store.close()
    return 0
# x
