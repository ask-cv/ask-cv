---
title: AskCV setup on Windows
---

# AskCV setup on Windows

Before starting, accept your GitHub organization invitation and check that you can open the [AskCV board](https://github.com/orgs/ask-cv/projects/1/views/1). Your account needs Write access to the repository and board.

## 1. Install the tools

Check `wsl --version` in PowerShell. If WSL is missing, run `wsl --install --no-distribution` in **PowerShell as administrator** and restart Windows if prompted. [Microsoft WSL guide](https://learn.microsoft.com/en-us/windows/wsl/basic-commands)

In regular PowerShell, install any tools you are missing:

```powershell
winget install --id Git.Git --exact
winget install --id GitHub.cli --exact
winget install --id Microsoft.VisualStudioCode --exact
winget install --id Docker.DockerDesktop --exact
winget install --id astral-sh.uv --exact
winget install --id ezwinports.make --exact
```

Open a new PowerShell window to refresh PATH. Start Docker Desktop, complete first-run setup, and use its WSL 2 backend. Check that `docker version` shows a **Server** section and that `docker compose version`, `git --version`, `gh --version`, `code --version`, `uv --version`, and `make --version` all run. [Docker Desktop setup](https://docs.docker.com/desktop/setup/install/windows-install/)

## 2. Sign in and clone with SSH

Run this in regular PowerShell. Follow GitHub CLI's prompts to sign in with your own GitHub account and create or upload a public SSH key. Set a passphrase if you create a key. [GitHub CLI sign-in](https://cli.github.com/manual/gh_auth_login)

```powershell
gh auth login --hostname github.com --git-protocol ssh --web
gh auth status
```

Enable the Windows SSH agent in **PowerShell as administrator**:

```powershell
Set-Service -Name ssh-agent -StartupType Automatic
Start-Service -Name ssh-agent
```

In regular PowerShell, load your key. Substitute the key path if you chose a different filename. When `ssh` first asks you to trust GitHub, compare the displayed fingerprint before accepting it. The success message should show your GitHub username. [GitHub SSH fingerprints](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints)

```powershell
ssh-add "$env:USERPROFILE\.ssh\id_ed25519"
ssh -T git@github.com
```

In the Windows folder where you keep projects, clone AskCV. Set your name and an email associated with your GitHub account. You can copy your GitHub no-reply address from [GitHub email settings](https://github.com/settings/emails).

```powershell
git -c core.sshCommand=C:/Windows/System32/OpenSSH/ssh.exe clone git@github.com:ask-cv/ask-cv.git
Set-Location ask-cv
git config --local core.sshCommand C:/Windows/System32/OpenSSH/ssh.exe
git config --local user.name "Your Name"
git config --local user.email "your-github-email@example.com"
uv python install
uv sync --locked
code .
```

In VS Code, install Microsoft's **Python** extension if needed and select `.venv\Scripts\python.exe` as the interpreter. Verify `uv run --locked python --version` matches `.python-version`.

## 3. Verify the app and your GitHub access

From the repository root, run the checks and start the API:

```powershell
make lint
make test
make up
docker compose ps
curl.exe -i http://127.0.0.1:8000/health
make down
```

Look for a healthy `api` container and an HTTP `200` response with `{"status":"ok"}`. `make down` stops the app. The [README](https://github.com/ask-cv/ask-cv#run-the-api-with-docker-compose) lists the equivalent commands and how to change the host port if `8000` is busy.

Verify that you can push a feature branch. Run these from your fresh checkout:

```powershell
$askCvLogin = gh api user --jq .login
git switch -c "onboarding/$askCvLogin"
git push -u origin HEAD
```

Record the health result and the branch name on [issue #1](https://github.com/ask-cv/ask-cv/issues/1).
