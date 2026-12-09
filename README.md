<p align="center">
  <a href="https://github.com/lupaxa-database-toolbox">
    <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/organisations/database-toolbox/readme-logo.png" alt="Database Toolbox" />
  </a>
</p>

<h1 align="center">MySQL User Permissions</h1>

MySQL User Permissions lists MySQL accounts and their global privileges. It connects to the `mysql` system database and joins `mysql.user` with `information_schema.user_privileges`.

The PyPI name is `lupaxa-mysql-user-permissions`. The import path is `lupaxa.mysql_user_permissions`. The console script is `mysql-user-permissions`.

## Install

```bash
pip install lupaxa-mysql-user-permissions
```

Requires Python 3.11 or newer.

## Examples

Print every account. `--port` defaults to `3306`. The login needs permission to read the privilege tables.

```bash
mysql-user-permissions \
  --username root \
  --password secret \
  --hostname db.example.com
```

Write the same list to a file:

```bash
mysql-user-permissions \
  --username root \
  --password secret \
  --hostname db.example.com \
  --port 3306 \
  --output users.txt
```

A report looks like this:

```text
+--------+-----------+---------------------------+
| User   | Host      | Privileges                |
+--------+-----------+---------------------------+
| app    | %         | SELECT, INSERT, UPDATE    |
| root   | %         | SELECT, INSERT, UPDATE, … |
+--------+-----------+---------------------------+
```

Privileges are the global set. Database-level and table-level grants are not expanded. Omit `--output` to print to the terminal.

<a href="https://github.com/the-lupaxa-project">
  <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/components/footer-for-child-orgs.svg" alt="The Lupaxa Project Footer" width="100%" />
</a>
