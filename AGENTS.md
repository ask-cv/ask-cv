# AskCV development guidance

AskCV is a Docker-first FastAPI résumé and portfolio service and a hands-on software engineering learning project.

## Working on a task

- Read the linked GitHub issue and its acceptance criteria. Check the current branch and working tree before editing. Preserve existing contributor changes.
- For learner-owned issues, start with hints, explanations, or review. Implement the task when explicitly asked.
- Use the [Windows setup guide](docs/windows-setup.md) and the [README](README.md) for setup and commands. Check that the tools are available before running them.
- Use uv and `uv.lock`. Run `make lint` and `make test` for code changes. When changing app startup or container behavior, run the app with Docker Compose and verify `GET /health`.
- Use fictional résumé data in the repository. Keep `.env`, credentials, and real résumé files local. Use placeholders in `.env.example`.

## GitHub and handoffs

- Use a feature branch and open a pull request against `main`. Link the issue when applicable and summarize what you verified. Enable auto-merge when requested and let the required checks run.
- Use the GitHub connector first. If it lacks the operation, check for authenticated `gh` and use GitHub CLI or the API. Ask before switching to browser automation.
- When handing off, include the issue or PR link, current branch, completed work, verification results, and the next step or blocker.
