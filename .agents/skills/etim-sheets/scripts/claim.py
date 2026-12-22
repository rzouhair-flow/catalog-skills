#!/usr/bin/env python3
"""Claim the next ETIM batched sheets unit and hydrate lean_view cache on disk."""

from catalog_skills.etim_cli import run_claim_cli

if __name__ == "__main__":
    raise SystemExit(run_claim_cli("sheets"))
