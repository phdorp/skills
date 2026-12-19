import argparse
import re
from collections import Counter

from tally.filters import ignore

WORD = re.compile(r"[a-z']+")


def count_words(text, ignored=()):
    return Counter(ignore(WORD.findall(text.lower()), ignored))


def format_counts(counts):
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [f"{word} {n}" for word, n in ranked]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
    parser.add_argument("file", help="text file to count")
    parser.add_argument("--ignore", action="append", default=[], metavar="WORD",
                        help="leave WORD out of the counts (repeatable)")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as f:
        counts = count_words(f.read(), args.ignore)
    for line in format_counts(counts):
        print(line)
    return 0
