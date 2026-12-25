import argparse
import json
import re
from collections import Counter

from .report import rank

WORD = re.compile(r"[a-z']+")


def count_words(text):
    return Counter(WORD.findall(text.lower()))


def format_counts(counts):
    ranked = rank(counts)
    return [f"{word} {n}" for word, n in ranked]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
    parser.add_argument("file", help="text file to count")
    parser.add_argument("--min", type=int, default=1, metavar="N",
                        help="leave out words counted fewer than N times")
    parser.add_argument("--json", action="store_true", help="print one JSON object")
    parser.add_argument("--compare", metavar="OLD", help="print what changed since OLD")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as f:
        counts = count_words(f.read())
    if args.compare:
        with open(args.compare, encoding="utf-8") as f:
            old = count_words(f.read())
        for word in sorted(set(old) | set(counts)):
            change = counts.get(word, 0) - old.get(word, 0)
            if change:
                print(f"{word} {change:+d}")
        return 0
    counts = {word: n for word, n in counts.items() if n >= args.min}
    if args.json:
        print(json.dumps(dict(rank(counts)), ensure_ascii=False))
        return 0
    for line in format_counts(counts):
        print(line)
    return 0
