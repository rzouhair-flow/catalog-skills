"""Reproducible spread across the sorted product inventory."""

from collections.abc import Iterable


def product_sample(urls: Iterable[str]) -> list[str]:
    inventory = sorted({url.strip() for url in urls if url.strip()})
    size = min(200, (len(inventory) + 9) // 10)
    # Take the midpoint of each equal-width slice, independent of sitemap order.
    return [inventory[(2 * i + 1) * len(inventory) // (2 * size)] for i in range(size)]
