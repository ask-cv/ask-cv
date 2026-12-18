---
title: Deployment and releases
---

# Deployment and releases

## GitHub Pages

GitHub Pages hosts the static documentation in `docs/`. Run the FastAPI service locally using the [project README](https://github.com/ask-cv/ask-cv#run-the-api-with-docker-compose).

1. In [Settings → Pages](https://github.com/ask-cv/ask-cv/settings/pages), select **GitHub Actions** as the publishing source. A repository administrator does this once.
2. Pushes to `main` publish the documentation once Python checks, the Docker smoke test, and the documentation build pass. Pull requests build the documentation for validation.
3. To deploy the current `main` on demand, open [Actions → CI](https://github.com/ask-cv/ask-cv/actions/workflows/ci.yml), select **Run workflow**, and keep `main` selected. Open the **Deploy documentation** job for the published URL.

## Engineering roadmap

Edit `docs/roadmap/index.html` on a feature branch and open a pull request. The page is standalone HTML without Jekyll front matter. Keep the initial progress empty and use public links. A successful build on `main` publishes the [roadmap](roadmap/) with the rest of the documentation. Each visitor tracks progress in their own browser. **Save a copy** exports a personal snapshot.

## Milestone releases

Create a GitHub Release when a group of changes reaches a meaningful milestone, such as the first working profile page. Use `v0.x.0` for milestones during initial development and `v0.x.y` for fixes to a released milestone. The documentation follows successful `main` builds between releases.

1. Merge the changes for the milestone, including any version bump in `pyproject.toml`. Wait for Python quality, Docker smoke test, and Build documentation to pass on `main`.
2. Open [Actions → Publish a release](https://github.com/ask-cv/ask-cv/actions/workflows/release.yml), select `main`, enter the matching tag such as `v0.1.0`, and click **Run workflow**. The workflow checks CI for the selected commit, then creates the tag and publishes the release.
3. Open [Releases](https://github.com/ask-cv/ask-cv/releases) to verify the tag and notes. GitHub fills in **What's included** with merged PR titles, authors, and links, using the previous release as the comparison point when one exists.
