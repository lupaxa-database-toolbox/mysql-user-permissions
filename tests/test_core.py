"""Core behaviour without a live MySQL server."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from lupaxa.mysql_user_permissions.core import USER_PRIVILEGES_QUERY, MySQLUserPermissionsFetcher, format_table


def test_format_table_includes_headers_and_cells() -> None:
    table = format_table(["User", "Host", "Privileges"], [["app", "%", "SELECT"]])
    assert "User" in table
    assert "Host" in table
    assert "Privileges" in table
    assert "app" in table
    assert "%" in table
    assert "SELECT" in table


def test_fetch_users_and_permissions_uses_legacy_query() -> None:
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        {"user": "root", "host": "localhost", "privileges": "ALL PRIVILEGES"},
    ]
    fetcher = MySQLUserPermissionsFetcher(username="u", password="p", hostname="h")
    fetcher.cursor = mock_cursor
    table = fetcher.fetch_users_and_permissions()
    mock_cursor.execute.assert_called_once_with(USER_PRIVILEGES_QUERY)
    assert "root" in table
    assert "localhost" in table
    assert "ALL PRIVILEGES" in table


@patch("lupaxa.mysql_user_permissions.core.mysql.connector.connect")
def test_display_writes_output_file(mock_connect: MagicMock, tmp_path) -> None:
    mock_connection = MagicMock()
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [{"user": "dba", "host": "%", "privileges": "SELECT"}]
    mock_connection.cursor.return_value = mock_cursor
    mock_connect.return_value = mock_connection
    outfile = tmp_path / "permissions.txt"
    fetcher = MySQLUserPermissionsFetcher(username="u", password="p", hostname="h", output=str(outfile))
    fetcher.display_users_and_permissions()
    text = outfile.read_text(encoding="utf-8")
    assert "dba" in text
    assert "SELECT" in text
    fetcher.close_connection()
