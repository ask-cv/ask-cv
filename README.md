# AskCV

AskCV is an interactive résumé and portfolio. The first version will display a candidate profile and let visitors ask questions about the experience, skills, and projects shown there.

## First milestone

Build a Python API that serves a fictional profile from a reusable `Profile` model. Use it to render a simple profile page. PDF import and résumé Q&A are later milestones.

## Windows development

Use PowerShell with Git for Windows and Python 3.13. Verify the tools with `git --version` and `py -3.13 --version`. If the `py` launcher is unavailable, `python --version` should report Python 3.13. The setup issue tracks getting the first development machine ready.

## Contributing

1. Pick a GitHub issue and create a branch from `main`.
2. Make the change and run the checks described in the issue or pull request.
3. Open a pull request and link the issue with `Closes #<issue-number>`.
4. Request a review, address feedback, and merge after approval and passing checks.

Use fictional profile data in examples, tests, and screenshots. Keep local configuration in `.env`. If configuration is needed, document the variable names in `.env.example` with placeholder values.
