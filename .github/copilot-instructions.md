# Copilot instructions for gpters-20th templates

Purpose: help AI coding agents be immediately productive in this repo.

- **Big picture**: This repository is a collection of Markdown templates, prompt patterns, and Claude Code helpers aimed at building automation case studies over 4 weeks. The active areas are:
  - `CLAUDE.md` — project dashboard / onboarding template (starter commands like `/setup-workspace`, `/clarify`, `/git-commit`).
  - `.claude/` — Claude Code command/skill/agent definitions (see `.claude/commands/` and `.claude/skills/`).
  - `docs/` — guides, prompt templates, and wiki (use when searching for conventions or examples).
  - `gpters-w1-practice/` — practice prompts and step-by-step examples.

- **What matters when editing**:
  - Preserve file structure and headings; many workflows rely on specific command pages under `.claude/commands/` (e.g. `.claude/commands/setup-workspace.md`).
  - Filenames frequently use date prefixes (e.g. `20260106_...`) and emojis; keep naming style consistent for discoverability.
  - Content is predominantly Korean — do not translate or change tone unless creating a parallel translated file.

- **Key workflows and where to look**:
  - Onboarding & flow examples: `CLAUDE.md` (root) and `.claude/commands/*.md` (commands referenced by users).
  - Prompt templates: `docs/prompts/` and `gpters-w1-practice/prompt/` for canonical examples of prompt structure and step breakdowns.
  - How-to references: `docs/wiki/` (e.g. `docs/wiki/python-setup-guide.md`, `docs/wiki/git-setup-and-usage.md`).

- **Repository-specific patterns**:
  - Commands and skills are documented as Markdown pages under `.claude/` and are treated as runtime definitions for the Claude Code workflow.
  - Many pages show an explicit slash-command flow (e.g. `/setup-workspace` → fills `CLAUDE.md`). Anchor edits to those documented flows.
  - Reuse snippets from `docs/prompts/` when creating new prompts; mirror headings like `워크플로우`, `목표`, and example code blocks.

- **When adding a new feature or prompt**:
  - Add the command/skill documentation under `.claude/commands/` or `.claude/skills/` and include a short example of invocation and the expected effect on `CLAUDE.md`.
  - Add a matching example in `gpters-w1-practice/` or `docs/prompts/` to demonstrate real usage.
  - Keep changes in a small PR with a descriptive title (e.g., `docs: add clarify command example`) and include rendered Markdown screenshots if the change affects user-facing flows.

- **Build / test / run notes**:
  - This repo contains documentation and templates; there is no compiled build or automated test suite to run. Verify changes by previewing Markdown in your local editor or GitHub PR preview.

- **Search tips for agents**:
  - To find behavior examples, search for `/clarify`, `/setup-workspace`, or `/git-commit` across the repo — these anchor how content flows between files.
  - Check `docs/wiki/` for environment setup instructions before proposing code that assumes Python or other tools.

If any area is unclear or you want examples for a specific change (e.g., add a new command, create a prompt variant), ask and I will update this guidance with file-level examples.
