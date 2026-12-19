def ignore(words, ignored):
    """The words not in `ignored`, in order."""
    ignored = {w.lower() for w in ignored}
    return [w for w in words if w not in ignored]
