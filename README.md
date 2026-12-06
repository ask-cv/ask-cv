# AskCV

AskCV is an interactive résumé and portfolio. The first version will display a candidate profile and let visitors ask questions about the experience, skills, and projects shown there.

See the [product vision](docs/product-vision.md) for the owner and visitor journeys, delivery milestones, and implementation epics.

## First milestone

Build a Python API that serves a fictional profile from a reusable `Profile` model. Use it to render a simple profile page. PDF import and résumé Q&A are later milestones.

## Windows development

For a fresh laptop, follow the [Windows setup guide](docs/windows-setup.md) to install the tools, sign in to GitHub, clone the repository, and open it in VS Code. With the tools installed, create the local environment from the repository root:

```powershell
uv python install
uv sync --locked
```

### Run the API with Docker Compose

Start Docker Desktop, then run the following from the repository root.

```powershell
make up
curl.exe -fsS http://127.0.0.1:8000/health
```

The endpoint responds with `{"status":"ok"}`. The API docs are available at <http://127.0.0.1:8000/docs>. To change the host port, copy `.env.example` to `.env`, edit `ASKCV_PORT`, and use that port when making requests.

Open <http://127.0.0.1:8000/> to view the sample profile and
<http://127.0.0.1:8000/profile> to compare the same data as JSON. The page
uses Jinja2 on the server. **Refresh profile** uses HTMX from jsDelivr
to update the profile in place. If the script is unavailable, the link reloads the page.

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

## Deployment and releases

See the [deployment and release guide](docs/deployment.md) for GitHub Pages setup, manual deployments from `main`, and milestone releases with generated PR notes.
