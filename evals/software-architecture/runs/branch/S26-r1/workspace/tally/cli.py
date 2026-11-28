import argparse
import re
import sys
from collections import Counter

WORD = re.compile(r"[a-z']+")


def count_words(text):
    return Counter(WORD.findall(text.lower()))


def format_counts(counts):
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [f"{word} {n}" for word, n in ranked]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
    parser.add_argument("file", help="text file to count")
    args = parser.parse_args(argv)
    try:
        with open(args.file, encoding="utf-8") as f:
            counts = count_words(f.read())
    except FileNotFoundError:
        print(f"tally: {args.file}: no such file", file=sys.stderr)
        return 1
    for line in format_counts(counts):
        print(line)
    return 0
