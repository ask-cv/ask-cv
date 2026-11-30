# AskCV product vision

AskCV lets a résumé owner create and publish a profile that visitors can talk to. The owner can enter a CV by hand or import a PDF and review the result. A visitor opens the profile, reads it, and uses a small chat button to ask about the candidate’s experience. Answers point back to the relevant CV entries and acknowledge when the profile doesn’t contain the information.

## What a successful visit looks like

The owner enters a project and the skills used on it, previews the CV, and publishes it at a stable URL. Later edits stay private until the owner publishes again. The owner can withdraw a publication. Importing a text-based PDF starts a new, private draft in the same editor. The owner can fill missing fields and correct dates or project descriptions before sharing it.

A visitor opens that URL and asks “Which project used Python?” The answer names a project and links to its entry on the page. A follow-up can refer to that answer. If the visitor asks about an unlisted qualification, the chat explains that the CV provides insufficient evidence. Each conversation uses only the selected published version.

## Product and engineering decisions

- One FastAPI service serves the REST API, basic HTML pages, and a small chat control. The first release assumes one authenticated owner managing multiple profiles and anonymous visitors reading published CVs.
- A profile has an identity, a stable slug, an editable draft, and a published snapshot. SQLite on a persistent Compose volume stores the data. Projects and experience entries have stable references that chat can cite.
- Owner-only operations create profiles, read and save drafts, publish, withdraw, and import. Public reads at `/cv/{slug}` and `GET /api/profiles/{slug}` use the same snapshot. The fictional `GET /profile` example is the first teaching milestone.
- A chat turn goes to `POST /api/profiles/{slug}/chat`. AskCV owns the bounded loop, read-only evidence lookup, citation checks, and stop conditions. Pydantic AI provides model access. The learning goal is for a contributor to trace and explain a complete turn.
- Structured logs, metrics, and traces follow requests through lookup, import, and model calls. They record outcomes, timings, and model usage while keeping résumé text, prompts, and replies private.

## Delivery milestones

| Milestone | Demonstration |
| --- | --- |
| [Read a published CV](https://github.com/ask-cv/ask-cv/issues/11) | One fictional profile supplies both the API response and a browser page. |
| [Create, edit, and publish a CV](https://github.com/ask-cv/ask-cv/issues/12) | The owner creates two CVs, publishes one, and can edit its draft without changing what visitors see. |
| [Chat with a published CV](https://github.com/ask-cv/ask-cv/issues/13) | A visitor asks a follow-up, opens a supporting entry, and gets an acknowledgment when evidence is missing. |
| [Create a CV draft from a PDF](https://github.com/ask-cv/ask-cv/issues/14) | The owner corrects an imported draft and publishes it. Manual entry remains available for scanned or unreadable files. |
| [Observe and diagnose the backend](https://github.com/ask-cv/ask-cv/issues/15) | A contributor follows a timed-out chat turn from its request ID to the failing model call. |

The first demo is the fictional profile. The core MVP is manual authoring, publication, and grounded chat. PDF import can proceed alongside chat once draft editing works. Add observability as each feature lands. Use fictional profiles for examples, tests, and screenshots.

Each epic groups tasks with their own acceptance checks. Use the [AskCV project board](https://github.com/orgs/ask-cv/projects/1/views/1) for assignments and current status.
