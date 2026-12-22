#!/usr/bin/env python3
"""Release a claimed ETIM work unit with a reason."""

from catalog_skills.etim_cli import run_release_cli

if __name__ == "__main__":
    raise SystemExit(run_release_cli())
