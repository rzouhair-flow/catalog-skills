#!/usr/bin/env python3
"""Run free catalog gather stages within the service concurrency cap."""

from catalog_skills.catalog_cli import run_gather_cli

if __name__ == "__main__":
    raise SystemExit(run_gather_cli())
