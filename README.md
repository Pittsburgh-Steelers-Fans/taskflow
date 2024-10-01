# Taskflow

A command-line task management tool for development teams. Track work, assign tasks, and stay organised without leaving the terminal.

## Features

- Create, update, and close tasks from the command line
- Priority levels: low, medium, high, critical
- Tag-based organisation and filtering
- SQLite-backed persistent storage (no server required)
- Rich terminal output with colour-coded priorities
- Export tasks to CSV (coming soon)

## Installation

```bash
pip install taskflow
```

## Quick Start

```bash
# Add a task
tf task add "Fix login redirect bug" --priority high --assignee alice

# List open tasks
tf task list

# Mark as done
tf task done 7

# Filter by priority
tf task list --priority critical
```

## Configuration

Create `~/.taskflow/config.toml` to customise behaviour:

```toml
[display]
show_done = false
theme = "default"

[notifications]
enabled = true
```

See [docs/configuration.md](docs/configuration.md) for all options.

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

MIT
