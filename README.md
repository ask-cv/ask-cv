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

### Configure owner sign-in locally

Public pages work without credentials. Sign-in stays disabled until you set
both owner variables. With `uv sync --locked` complete, generate an Argon2id
hash in a terminal. The password prompt hides your input.

```powershell
uv run --locked python -c "from getpass import getpass; from pwdlib import PasswordHash; print(PasswordHash.recommended().hash(getpass('Owner password: ')))"
```

Create `.env` from `.env.example` if it does not already exist. Choose a
username and paste the **entire** printed hash between single quotes so
Docker Compose preserves the dollar signs. Keep real values out of Git.

```dotenv
ASKCV_OWNER_USERNAME=<your-username>
ASKCV_OWNER_PASSWORD_HASH='<generated-argon2id-hash>'
```

Run `make up` after changing these values. Open <http://127.0.0.1:8000/admin>
and enter your username and the original password. Refresh the dashboard,
select **Sign out**, then open the same URL again to confirm it asks you
to sign in. The public profile at `/` stays available throughout.

The default single Uvicorn process holds one active session in memory.
It expires after eight hours, on sign-out, on a new sign-in, or on restart.
Multiple workers would require shared session storage. Use HTTPS outside
local development so the session cookie is marked Secure.

For future owner API routes and form submissions, add
`dependencies=[Depends(require_owner)]` to the route decorator, importing
`require_owner` from `app.auth`. Missing or expired sessions return HTTP 401.
The HTML dashboard redirects guests to the sign-in page.

## Contributing

1. Pick a GitHub issue and create a branch from `main`.
2. Make the change and run the checks described in the issue or pull request.
3. Open a pull request and link the issue with `Closes #<issue-number>`.
4. Request a review, address feedback, and merge after approval and passing checks.

Use fictional profile data in examples, tests, and screenshots. Keep local configuration in `.env`. If configuration is needed, document the variable names in `.env.example` with placeholder values.

## Deployment and releases

See the [deployment and release guide](docs/deployment.md) for GitHub Pages setup, manual deployments from `main`, and milestone releases with generated PR notes.
