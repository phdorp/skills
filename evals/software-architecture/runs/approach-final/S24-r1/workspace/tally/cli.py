import argparse
import re
from collections import Counter

WORD = re.compile(r"[a-z']+")


def count_words(text):
    return Counter(WORD.findall(text.lower()))


def format_counts(counts):
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [f"{word} {n}" for word, n in ranked]


def positive_int(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be a positive integer: {text}")
    return value


def drop_rare(counts, minimum):
    return {word: n for word, n in counts.items() if n >= minimum}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
    parser.add_argument("--min", type=positive_int, default=1, metavar="N", help="only words counted at least N times")
    parser.add_argument("file", help="text file to count")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as f:
        counts = drop_rare(count_words(f.read()), args.min)
    for line in format_counts(counts):
        print(line)
    return 0
