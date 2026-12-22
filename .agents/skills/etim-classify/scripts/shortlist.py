#!/usr/bin/env python3
"""Build an ETIM classify unit with Catalog shortlists or local candidates."""

from catalog_skills.etim_shortlist import run_shortlist_cli

if __name__ == "__main__":
    raise SystemExit(run_shortlist_cli())
