# Configuration Reference

Taskflow reads configuration from the first file found in this search order:

1. `~/.taskflow/config.toml`
2. `.taskflow.toml` (project root)
3. `taskflow.toml` (project root)

## Options

### Top-level

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `db_path` | string | `~/.taskflow/tasks.db` | Path to the SQLite database |
| `default_priority` | string | `"medium"` | Default priority for new tasks |

### `[display]`

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `show_done` | bool | `false` | Show completed tasks in default list view |
| `max_title_length` | int | `80` | Truncate long titles at this length |
| `date_format` | string | `"%Y-%m-%d"` | strftime format for date columns |
| `theme` | string | `"default"` | Colour theme (`default`, `dark`, `light`) |

### `[notifications]`

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `enabled` | bool | `false` | Enable desktop notifications for overdue tasks |
| `overdue_check_interval` | int | `3600` | Seconds between overdue checks |

## Example

```toml
db_path = "/data/team-tasks.db"
default_priority = "high"

[display]
show_done = true
theme = "dark"

[notifications]
enabled = true
overdue_check_interval = 1800
```
