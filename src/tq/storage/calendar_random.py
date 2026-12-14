"""Storage layer: the one source of the random texts of the Google Calendar sign-in."""

import secrets

_RANDOM_BYTES = 48  # 48 bytes encode to 64 URL-safe characters, within a PKCE verifier's 43 to 128


def random_text() -> str:
    """Return a random text of 64 URL-safe characters.

    Used for the sign-in's state, its PKCE verifier and temporary file names.

    Returns:
        Letters, digits, ``-`` and ``_``, from the operating system's random source.
    """
    return secrets.token_urlsafe(_RANDOM_BYTES)
