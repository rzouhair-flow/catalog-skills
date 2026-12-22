#!/usr/bin/env python3
"""Claim next blind catalog audit job and extract compact live-page evidence."""

from catalog_skills.catalog_cli import run_audit_claim_cli

if __name__ == "__main__":
    raise SystemExit(run_audit_claim_cli())
