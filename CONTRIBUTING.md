# Contributing

Contributions, bug reports, and feature suggestions are welcome.

## Development Workflow

1. Fork the repository and create a feature branch from `main`:
   ```bash
   git checkout -b feat/your-feature-name
   ```
2. Set up a local virtual environment and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Configure `.env` from `.env.example` and initialize MySQL with `database/schema.sql` (and optionally `database/seed.sql`).
4. Make focused, well-tested changes following PEP 8 for Python and clear SQL formatting for database changes.
5. Verify your changes locally before opening a Pull Request with a concise summary of what changed and why.

## Reporting Issues

When opening an issue, include steps to reproduce, expected vs. actual behavior, and your Python/MySQL versions.

