import argparse
import json
import sys
import urllib.request

from notes import __version__
from notes.store import Store, default_path

RELEASES = "https://pypi.org/pypi/notes-cli/json"


def newest_release():
    """The newest published version, or None when it cannot be determined."""
    try:
        with urllib.request.urlopen(RELEASES, timeout=3) as response:
            return json.load(response)["info"]["version"]
    except (OSError, ValueError, KeyError):
        return None


def main(argv=None):
    parser = argparse.ArgumentParser(prog="notes", description="Keep short notes.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("add", help="add a note").add_argument("text")
    sub.add_parser("list", help="list all notes")
    sub.add_parser("search", help="find notes containing a term").add_argument("term")
    version = sub.add_parser("version", help="print the installed version")
    version.add_argument("--check", action="store_true", help="also name a newer release")
    args = parser.parse_args(argv)
    if args.command == "version":
        print(__version__)
        if args.check:
            newest = newest_release()
            if newest and newest != __version__:
                print(f"newer release: {newest}")
        return 0
    try:
        store = Store(default_path())
    except Exception as e:  # arc42 section 8: errors go to stderr, exit code 1
        print(f"notes: {e}", file=sys.stderr)
        return 1
    try:
        if args.command == "add":
            note = store.add(args.text)
            print(note.id)
        else:
            found = store.all() if args.command == "list" else store.search(args.term)
            for note in found:
                print(f"{note.id}\t{note.created}\t{note.text}")
    finally:
        store.close()
    return 0

# reviewed
