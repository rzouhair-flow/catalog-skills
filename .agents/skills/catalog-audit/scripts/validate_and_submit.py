#!/usr/bin/env python3
"""Validate blind catalog audit observations locally and submit to Catalog."""

from catalog_skills.catalog_cli import run_audit_submit_cli

if __name__ == "__main__":
    raise SystemExit(run_audit_submit_cli())
