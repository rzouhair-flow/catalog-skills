#!/usr/bin/env python3
"""Concurrently fetch and extract structured product evidence + PDF excerpts (0 LLM tokens)."""

from catalog_skills.etim_shortlist import run_extract_pages_cli

if __name__ == "__main__":
    raise SystemExit(run_extract_pages_cli())
