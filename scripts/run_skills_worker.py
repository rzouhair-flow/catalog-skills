#!/usr/bin/env python3
"""Run the headless server skills queue worker (zero LangGraph)."""

from catalog_skills.skills_worker import run_worker_cli

if __name__ == "__main__":
    raise SystemExit(run_worker_cli())
