"""Structured backend bootstrap validation entrypoint."""

from __future__ import annotations

import argparse
import sys

from app.core.bootstrap import collect_bootstrap_report, emit_bootstrap_events, wait_for_database
from app.core.operational import SystemState


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--phase",
        choices=["database", "full"],
        default="full",
    )
    args = parser.parse_args()

    if args.phase == "database":
        wait_for_database()
        return

    report = collect_bootstrap_report()
    emit_bootstrap_events(report.events)

    if report.state == SystemState.FAILED:
        sys.exit(1)


if __name__ == "__main__":
    main()
