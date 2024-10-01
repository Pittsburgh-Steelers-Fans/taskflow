# Contributing to Taskflow

Thank you for your interest in contributing!

## Development Setup

```bash
git clone https://github.com/Pittsburgh-Steelers-Fans/taskflow.git
cd taskflow
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install
```

## Running Tests

```bash
pytest
pytest --cov=taskflow --cov-report=term-missing
```

## Code Style

We use `black` for formatting and `flake8` for linting. Run them before committing:

```bash
black taskflow tests
flake8 taskflow tests
```

## Submitting Changes

1. Fork the repository
2. Create a feature branch from `main`
3. Make your changes and add tests
4. Ensure `pytest` and linters pass
5. Open a pull request using the provided template

## Commit Message Format

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat: add CSV export command`
- `fix: handle special characters in task titles`
- `docs: update configuration reference`
- `test: add coverage for tag filtering`
- `refactor: extract filter builder class`
