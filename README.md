# AskCV

AskCV is an interactive résumé and portfolio. The first version will display a candidate profile and let visitors ask questions about the experience, skills, and projects shown there.

## First milestone

Build a Python API that serves a fictional profile from a reusable `Profile` model. Use it to render a simple profile page. PDF import and résumé Q&A are later milestones.

## Windows development

Use PowerShell with Git for Windows and Docker Desktop. Install uv and, if you want the Make shortcuts, GNU Make. Open a new terminal after installing them so it picks up the updated PATH.

```powershell
winget install --id astral-sh.uv --exact
winget install --id ezwinports.make --exact
```

From the repository root, install the pinned Python and create the local environment. In VS Code, select `.venv\Scripts\python.exe` as the Python interpreter.

```powershell
uv python install 3.15.2
uv sync --locked
```

### Run the API with Docker Compose

Start Docker Desktop, then run the following from the repository root.

```powershell
make up
curl.exe -fsS http://127.0.0.1:8000/health
```

The endpoint responds with `{"status":"ok"}`. The API docs are available at <http://127.0.0.1:8000/docs>. To change the host port, copy `.env.example` to `.env`, edit `ASKCV_PORT`, and use that port when making requests.

| Task | GNU Make | Direct PowerShell command |
| --- | --- | --- |
| Run tests | `make test` | `uv run --locked python -m pytest` |
| Check lint and formatting | `make lint` | `uv run --locked ruff check .` followed by `uv run --locked ruff format --check .` |
| Fix lint and format code | `make fix` | `uv run --locked ruff check --fix .` followed by `uv run --locked ruff format .` |
| Build and start the API | `make up` | `docker compose up --build --detach --wait` |
| Stop the API | `make down` | `docker compose down` |

## Contributing

1. Pick a GitHub issue and create a branch from `main`.
2. Make the change and run the checks described in the issue or pull request.
3. Open a pull request and link the issue with `Closes #<issue-number>`.
4. Request a review, address feedback, and merge after approval and passing checks.

Use fictional profile data in examples, tests, and screenshots. Keep local configuration in `.env`. If configuration is needed, document the variable names in `.env.example` with placeholder values.
