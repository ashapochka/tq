"""Tests of ``calendar_random``: the one source of the sign-in's random texts."""

import secrets
import string

import pytest

from tq.storage.calendar_random import random_text


def test_a_random_text_is_64_characters_of_the_url_safe_alphabet() -> None:
    text = random_text()
    assert len(text) == 64
    assert set(text) <= set(string.ascii_letters + string.digits + "-_")


def test_a_random_text_fits_the_length_of_a_pkce_verifier() -> None:
    assert 43 <= len(random_text()) <= 128


def test_two_random_texts_differ() -> None:
    assert random_text() != random_text()


def test_the_text_comes_from_the_secrets_module(monkeypatch: pytest.MonkeyPatch) -> None:
    asked: list[int] = []

    def fixed(nbytes: int | None = None) -> str:
        asked.append(nbytes or 0)
        return "fixed-text"

    monkeypatch.setattr(secrets, "token_urlsafe", fixed)
    assert random_text() == "fixed-text"
    assert asked == [48]
