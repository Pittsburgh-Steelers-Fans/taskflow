# Changelog

All notable changes to this project are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

### Added
- Initial public release of the `taskflow` CLI tool

## [0.1.0] - 2024-10-10

### Added
- `tf task add` – create tasks with title, description, priority, assignee, due date
- `tf task list` – list open tasks with filtering and rich table output
- `tf task show` – show full task details
- `tf task done` – mark a task as done
- `tf task update` – update any task field
- `tf task delete` – permanently remove a task
- `tf task tag` – add or remove tags
- SQLite-backed persistent storage in `~/.taskflow/tasks.db`
- TOML configuration file support
