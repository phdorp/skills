import argparse
import re
from collections import Counter

WORD = re.compile(r"[a-z']+")


def count_words(text):
    return Counter(WORD.findall(text.lower()))


def format_counts(counts):
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [f"{word} {n}" for word, n in ranked]


def drop_rare(counts, min_count):
    return Counter({word: n for word, n in counts.items() if n >= min_count})


def positive_int(text):
    try:
        value = int(text)
    except ValueError:
        value = 0
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be a positive integer, got {text!r}")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tally", description="Count word frequencies.")
    parser.add_argument("file", help="text file to count")
    parser.add_argument("--min", type=positive_int, default=1, metavar="N",
                        help="only print words counted at least N times")
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8") as f:
        counts = drop_rare(count_words(f.read()), args.min)
    for line in format_counts(counts):
        print(line)
    return 0
