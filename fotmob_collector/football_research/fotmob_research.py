#!/usr/bin/env python3
"""Entry point for the standalone FotMob / Football Research Data Collector.

Supports all structured subcommands in `football_research.cli` (e.g.
`collect-fixture`, `collect-league`, `collect-upcoming`, `top-up`, `refresh-lookahead`,
`update-fixtures`, `report`, `inspect-fields`, `export`, `capabilities`), while preserving
compatibility with the original `--match-ids` flag.
"""

from __future__ import annotations

import sys

from football_research.cli import main as cli_main

_SUBCOMMANDS = {
    "collect-fixture",
    "collect-league",
    "collect-upcoming",
    "top-up",
    "refresh-lookahead",
    "ingest-raw",
    "update-fixtures",
    "report",
    "renormalize",
    "inspect-fields",
    "export",
    "capabilities",
    "-h",
    "--help",
}


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] not in _SUBCOMMANDS and "--match-ids" in args:
        # Translate the legacy --match-ids flag into collect-fixture.
        if "--match-ids" in args:
            idx = args.index("--match-ids")
            rest = args[:idx]
            ids: list[str] = []
            tail: list[str] = []
            in_ids = True
            for token in args[idx + 1 :]:
                if token.startswith("--"):
                    in_ids = False
                if in_ids:
                    ids.append(token)
                else:
                    tail.append(token)
            translated = ["collect-fixture", "--fixture", *ids, *rest, *tail]
            return cli_main(translated)
    return cli_main(args)


if __name__ == "__main__":
    raise SystemExit(main())
