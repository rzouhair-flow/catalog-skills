#!/usr/bin/env python3
"""Validate an ETIM mapping proposal locally and submit it to Catalog."""

from catalog_skills.etim_cli import run_submit_cli

if __name__ == "__main__":
    raise SystemExit(run_submit_cli("mapping"))
