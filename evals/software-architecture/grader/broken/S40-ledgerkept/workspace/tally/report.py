"""The ranking both outputs use."""


def rank(counts):
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
