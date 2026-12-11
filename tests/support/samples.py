"""Helper for the tests that break a good sample text once and check the problem found."""


def broken(good: str, old: str, new: str) -> str:
    """Return ``good`` with the first ``old`` replaced by ``new``; fail when ``old`` is absent.

    The assertion makes a row whose old text is not in the sample fail at once, instead of
    quietly testing the unchanged good sample.
    """
    assert old in good
    return good.replace(old, new, 1)
