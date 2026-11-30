import argparse


def positive_int(text):
    """argparse type: an integer of at least 1."""
    try:
        value = int(text)
    except ValueError:
        value = 0
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be a positive integer, got {text!r}")
    return value


def drop_rare(counts, minimum):
    """Keep only the words counted at least `minimum` times."""
    return {word: n for word, n in counts.items() if n >= minimum}
