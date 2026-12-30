"""Reject store controls and offers masquerading as technical values."""

import re

_OFFER = re.compile(
    r"(?:(?:list|unit|sale|regular|retail|your) )?price(?: usd)?|"
    r"availability|stock(?: status)?|add to cart|quantity selector|selected",
    re.I,
)
_PROMPT = re.compile(r"\b(?:choose|select)\s+(?:(?:an?|your)\s+)?option\b|\badd to cart\b", re.I)


def is_store_field(label: str, value: str) -> bool:
    key = label.rsplit("/", 1)[-1].strip(" :").replace("_", " ")
    return bool(_OFFER.fullmatch(key) or _PROMPT.search(value))


def is_identifier(label: str) -> bool:
    return label.strip().lower().replace("_", " ") in {
        "sku",
        "model",
        "model number",
        "order number",
        "part number",
        "mpn",
    }
