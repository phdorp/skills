import argparse
import re
from collections import Counter

from tally.filters import drop_rare, positive_int

WORD = re.compile(r"[a-z']+")


def count_words(text):
    return Counter(WORD.findall(text.lower()))


def format_counts(counts):
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [f"{word} {n}" for word, n in ranked]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
    parser.add_argument("file", help="text file to count")
    parser.add_argument("--min", type=positive_int, default=1, metavar="N",
                        help="only print words counted at least N times")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as f:
        counts = count_words(f.read())
    counts = drop_rare(counts, args.min)
    for line in format_counts(counts):
        print(line)
    return 0
