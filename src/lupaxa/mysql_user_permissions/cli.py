"""Command-line interface for MySQL user permissions."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from lupaxa.mysql_user_permissions.core import MySQLUserPermissionsFetcher


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch MySQL database users and their permissions.")
    parser.add_argument("--username", required=True, help="Username for the MySQL database")
    parser.add_argument("--password", required=True, help="Password for the MySQL database")
    parser.add_argument("--hostname", required=True, help="Hostname of the MySQL database server")
    parser.add_argument("--port", type=int, default=3306, help="Port number for the MySQL database server (default: 3306)")
    parser.add_argument("--output", help="Output filename (optional, if not provided will print to screen)")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""
    args = _parser().parse_args(list(argv) if argv is not None else None)
    fetcher = MySQLUserPermissionsFetcher(
        username=args.username,
        password=args.password,
        hostname=args.hostname,
        port=args.port,
        output=args.output,
    )
    try:
        fetcher.display_users_and_permissions()
    except (ConnectionError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1
    finally:
        fetcher.close_connection()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
