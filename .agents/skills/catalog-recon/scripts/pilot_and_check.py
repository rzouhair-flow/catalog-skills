#!/usr/bin/env python3
"""Validate free config YAML, run Catalog pilot, wait, and check collisions."""

from catalog_skills.catalog_cli import run_recon_pilot_cli

if __name__ == "__main__":
    raise SystemExit(run_recon_pilot_cli())
