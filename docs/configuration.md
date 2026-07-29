# Configuration Reference

Taskflow reads configuration from the first file found at these paths:

| Priority | Location |
|----------|----------|
| 1 | `~/.taskflow/config.toml` |
| 2 | `.taskflow.toml` (working directory) |
| 3 | `taskflow.toml` (working directory) |

## Top-level options

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `db_path` | string | `~/.taskflow/tasks.db` | SQLite database path |
| `default_priority` | string | `"medium"` | Default for `tf task add` |

## `[display]`

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `show_done` | bool | `false` | Show closed tasks in default list |
| `max_title_length` | int | `80` | Truncate titles at this length |
| `date_format` | string | `"%Y-%m-%d"` | strftime format for date columns |
| `theme` | string | `"default"` | `default`, `dark`, or `light` |

## `[notifications]`

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `enabled` | bool | `false` | Desktop notifications for overdue tasks |
| `overdue_check_interval` | int | `3600` | Seconds between checks |

## `[auth]`

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `provider` | string | `"noop"` | `"noop"` or `"ldap"` |

### `[auth.ldap]`

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `server` | string | `""` | LDAP server URI |
| `base_dn` | string | `""` | Base DN for searches |
| `bind_dn` | string | `""` | Service account DN |
| `user_filter` | string | `"(uid={username})"` | User search filter |
| `timeout` | int | `10` | Connection timeout (seconds) |

> **Security**: Never commit `bind_password` to version control.
> Use the `TASKFLOW_LDAP_BIND_PASSWORD` environment variable instead.

## Examples

See [`docs/examples/`](examples/) for ready-to-use config snippets.
