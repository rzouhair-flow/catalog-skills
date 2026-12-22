#!/usr/bin/env python3
"""Split a classify unit into subagent-sized chunks, or merge their proposals back."""

from catalog_skills.etim_shortlist import run_chunks_cli

if __name__ == "__main__":
    raise SystemExit(run_chunks_cli())
