"""Connect to MySQL and list global user privileges."""

from __future__ import annotations

from typing import Any, cast

import mysql.connector
from mysql.connector import errorcode
from mysql.connector.abstracts import MySQLCursorAbstract
from mysql.connector.connection import MySQLConnection

USER_PRIVILEGES_QUERY = """
SELECT user, host, GROUP_CONCAT(privilege_type SEPARATOR ', ') AS privileges
FROM mysql.user
LEFT JOIN information_schema.user_privileges ON CONCAT('\'', user, '\'@\'', host, '\'') = grantee
GROUP BY user, host
"""


def format_table(headers: list[str], rows: list[list[str]]) -> str:
    """Render headers and rows as a fixed-width ASCII table."""
    if not headers:
        return ""
    widths = [len(header) for header in headers]
    normalised: list[list[str]] = []
    for row in rows:
        cells = [str(cell) if cell is not None else "" for cell in row]
        normalised.append(cells)
        for index, cell in enumerate(cells):
            widths[index] = max(widths[index], len(cell))
    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    def render_row(cells: list[str]) -> str:
        padded = [cells[index].ljust(widths[index]) for index in range(len(headers))]
        return "| " + " | ".join(padded) + " |"

    lines = [border, render_row(headers), border]
    lines.extend(render_row(row) for row in normalised)
    lines.append(border)
    return "\n".join(lines)


class MySQLUserPermissionsFetcher:
    """Fetch MySQL users, hosts, and global privileges."""

    def __init__(self, *, username: str, password: str, hostname: str, port: int = 3306, output: str | None = None) -> None:
        self.credentials = {
            "username": username,
            "password": password,
            "hostname": hostname,
            "port": port,
        }
        self.output = output
        self.dbh: MySQLConnection | None = None
        self.cursor: MySQLCursorAbstract | None = None

    def connect_to_database(self) -> None:
        """Connect to the MySQL server using the ``mysql`` system database."""
        try:
            self.dbh = cast(
                MySQLConnection,
                mysql.connector.connect(
                    host=self.credentials["hostname"],
                    user=self.credentials["username"],
                    password=self.credentials["password"],
                    port=self.credentials["port"],
                    database="mysql",
                ),
            )
            self.cursor = self.dbh.cursor(dictionary=True)
        except mysql.connector.Error as err:
            if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
                raise ConnectionError("Something is wrong with your user name or password") from err
            if err.errno == errorcode.ER_BAD_DB_ERROR:
                raise ConnectionError("Database does not exist") from err
            raise ConnectionError(str(err)) from err

    def fetch_users_and_permissions(self) -> str:
        """Run the legacy privilege query and return a formatted table."""
        if self.cursor is None:
            raise RuntimeError("Not connected; call connect_to_database() first.")
        self.cursor.execute(USER_PRIVILEGES_QUERY)
        results = cast(list[dict[str, Any]], self.cursor.fetchall())
        rows = [[str(row["user"]), str(row["host"]), str(row["privileges"]) if row["privileges"] is not None else ""] for row in results]
        return format_table(["User", "Host", "Privileges"], rows)

    def display_users_and_permissions(self) -> str:
        """Connect, fetch privileges, and print or write the table."""
        self.connect_to_database()
        table = self.fetch_users_and_permissions()
        if self.output:
            with open(self.output, "w", encoding="utf-8") as outfile:
                outfile.write(table + "\n")
        else:
            print(table)
        return table

    def close_connection(self) -> None:
        """Close the cursor and connection."""
        if self.cursor is not None:
            self.cursor.close()
            self.cursor = None
        if self.dbh is not None:
            self.dbh.close()
            self.dbh = None
