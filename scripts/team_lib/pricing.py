"""Price one API response from the list prices in ``docs/team/prices.json``.

Prices are USD per million tokens. A model may have a ``long_prompt`` tier that
applies when the whole prompt (cached or not) is above its ``threshold``.
Web searches are counted elsewhere but not priced here.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from team_lib.transcripts import MessageUsage

PER_TOKEN = 1_000_000
PRICE_FIELDS = ("input", "output", "cache_read", "cache_write_5m", "cache_write_1h")


@dataclass(frozen=True)
class Price:
    """The five per-million-token prices of one tier."""

    input: float
    output: float
    cache_read: float
    cache_write_5m: float
    cache_write_1h: float


@dataclass(frozen=True)
class ModelPrice:
    """A model's prices: a base tier and an optional long-prompt tier."""

    base: Price
    threshold: int | None = None
    long: Price | None = None


def _price(data: dict[str, Any]) -> Price:
    return Price(**{field: float(data[field]) for field in PRICE_FIELDS})


def load_prices(path: Path) -> dict[str, ModelPrice]:
    """Load the price table: model id to its prices.

    Raises:
        OSError: the file cannot be read.
        ValueError: it is not JSON, has no ``models`` table, or a model lacks a
            price or has one that is not a number; the message names the file.
    """
    try:
        models = json.loads(path.read_text(encoding="utf-8"))["models"]
        table: dict[str, ModelPrice] = {}
        for model, data in models.items():
            long = data.get("long_prompt")
            if long:
                table[model] = ModelPrice(_price(data), int(long["threshold"]), _price(long))
            else:
                table[model] = ModelPrice(_price(data))
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise ValueError(
            f"{path}: not a valid price table (missing or not a number: {error})"
        ) from None
    return table


def cost(usage: MessageUsage, prices: dict[str, ModelPrice]) -> float | None:
    """Return the list-price cost of one response in USD, or None for an unknown model."""
    model = prices.get(usage.model)
    if model is None:
        return None
    tier = model.base
    if model.long is not None and model.threshold is not None and usage.prompt > model.threshold:
        tier = model.long
    total = (
        usage.input * tier.input
        + usage.output * tier.output
        + usage.cache_read * tier.cache_read
        + usage.cache_write_5m * tier.cache_write_5m
        + usage.cache_write_1h * tier.cache_write_1h
    )
    return total / PER_TOKEN
