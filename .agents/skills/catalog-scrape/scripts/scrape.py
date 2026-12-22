#!/usr/bin/env python3
"""Scrape a manufacturer starting from its website URL (robots -> discovery -> extraction)."""

from catalog_skills.site_scrape import run_scrape_cli

if __name__ == "__main__":
    raise SystemExit(run_scrape_cli())
