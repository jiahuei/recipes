# Guide for AI agents

This guide applies to OpenAI Codex, Claude Code, and other AI agents working on this offline cookbook and recording catalog.

The workflow adapts [Lulo’s agent guide](https://github.com/jiahuei/lulo/blob/1f9d5cda5673e9c77a1e162972a82547a78c1f6e/AGENTS.md). Read the [cookbook conventions](docs/CONVENTIONS.md) before editing recipes or generation code. Follow [QUICKSTART.md](QUICKSTART.md) and the [lint workflow](.github/workflows/lint.yml) for development checks and tool versions.

## Project layout

- [index.html](index.html) contains the searchable recipe gallery and video catalog. [catalog.md](catalog.md) maps each recording to its recipe files, when available.
- [cookbook/](cookbook/) holds one directory per distinct recipe at `cookbook/<id>/`. Use stable, lowercase, hyphenated IDs and classify recipes with `tags`. See [Spaghetti Aglio e Olio](cookbook/spaghetti-aglio-e-olio/recipe.md) for a typical recipe.
- Each `recipe.yaml` supplies a `recipe.md` and a standalone `recipe.html`. JPEG stills live in `images/`. [Tomato Beef Soup](recipe.md) is the exception. Keep its [HTML](recipe.html), Markdown, and [recipe-images/](recipe-images/) at the collection root to preserve existing links.
- The local `raw_videos/` directory contains the original recordings. Preserve their contents and exact filenames, including spaces and extension case.
- Read [HANDOFF.md](HANDOFF.md) for the schema and build instructions. Edit the YAML sources and shared [templates](templates/), then run `python3 generate.py`. [collection.yaml](collection.yaml) holds the featured ID order and non-recipe recordings.

## Core Principles

- **Find root causes.** Reproduce defects, identify the cause, and fix it. Avoid temporary workarounds.
- **Simplicity first.** Understand the problem and motivation. Make the smallest change that meets the requirement. Reuse existing patterns, the standard library, native browser features, or installed dependencies before adding code.
- **Validate the approach before implementing.** For non-trivial changes, distinguish the required outcome from the proposed implementation. Identify the behavior and data to preserve. Resolve uncertain behavior with authoritative documentation or a focused experiment. Derive checks from the required outcome.
- **Get buy-in for speculative robustness.** Before adding complexity solely for an unlikely edge case, explain the failure mode, evidence, impact, cost, and simpler alternative. Get the user's agreement before expanding scope. Continue authorized work while waiting.
- **Check shared data before editing.** Trace a change through the recipe, both views in the index, and the recording catalog. Inspect [generate.py](generate.py), its inputs and the relevant templates before changing rendered output.
- **Simplify after implementation.** Review the full change for unnecessary abstractions, branches, and defensive code. Simplify when behavior is preserved. Explain the trade-offs when simplification would change behavior.

## Workflow Orchestration

### 1. Planning

- For non-trivial work, create a concise implementation plan before editing. Re-plan when evidence invalidates the current approach.
- Proceed without waiting for approval when the requested outcome is clear and the changes are low-risk.
- Ask for clarification only when ambiguity would materially change behavior, content, data, security, or architecture.

### 2. Subagent Strategy

- Use subagents for independent research, parallel analysis, or review when useful. Give each subagent one focused task and avoid overlapping edits.
- Ask reviewers to challenge the necessity of the proposed mechanism and identify simpler existing alternatives, as well as checking correctness.

### 3. Task Tracking

- Use `tasks/todo.md` for substantial, multi-stage work when persistent tracking is useful. Mark items complete as you go. Skip the checklist for routine changes.
- At the end of each task, create `tasks/YYYY-MM-DD-<task-name>.md` using the completion date and a short, lowercase, hyphenated name. Follow [PR Descriptions](#pr-descriptions).
- Record only durable, project-specific lessons in `tasks/lessons.md`. Reconsider the approach after a correction and keep one-off preferences, speculation, and conversational details out of permanent instructions.

### 4. Verification Before Done

Run the strongest applicable checks available. Start with the affected files and expand to the collection for shared changes. With all local recordings present, run `python3 generate.py --check` to validate the sources and verify that all generated pages are up to date. Run `python3 -B -m unittest -v` for data and rendering checks. Open [index.html](index.html) directly in a browser to use the cookbook.

| Change | What to verify |
| --- | --- |
| Recipe content | Compare ingredients, quantities, yield, timing, steps, attribution, estimates, and stills across both formats and the source material. |
| Links and media | Resolve local links relative to the containing file. Decode URL escapes before checking filenames. Verify each Markdown image against the corresponding embedded JPEG in the recipe HTML. |
| Recipe HTML | Open the file offline. Check the ingredient checklist, cook mode navigation and exit, narrow-screen layout, and print preview. |
| Index or catalog | Compare the gallery's distinct recipes with the recording rows. Check totals, duplicate recordings, and recordings without recipes. Exercise both views, search, tag filters, empty results, and filter reset. |
| YAML or generation | Follow the [migration checks](HANDOFF.md#migration-checks), including unique IDs, required fields, valid ranges, media paths, timestamps, and agreement between rendered formats. |
| Documentation | Check relative links, examples, commands, and claims against the current files. Run applicable formatting and lint checks if configured. |

- Compare behavior before and after the change when practical. Add or update regression tests for reproducible defects when a test suite is available. Document the intent of each test.
- Fix failures introduced by the current change. Distinguish pre-existing failures from environment limitations and report the relevant command and error.
- Never claim a check passed unless it ran and passed. Identify skipped checks and explain why they could not run.
- Review the final changes and update affected documentation before reporting completion. Do not reformat unrelated files.

### 5. Repository Safety

- Inspect the relevant files before editing. When Git is available, check `git status` and the relevant diff. Preserve existing work.
- Do not use destructive Git commands, create branches, commit, push, publish, or open pull requests unless requested.
- Keep task records local and use synthetic or appropriately licensed fixtures for public CI. Keep recordings and private data local unless the user authorizes sharing. Avoid printing secrets or large embedded image and font data in command output.
- Keep unrelated refactors, formatting, dependency updates, and regenerated files out of the change.

## Recipe Conventions

### Recipes and recordings

- Keep one recipe per distinct dish. Use one source recording per demonstration. Check for duplicates before importing a capture and preserve the recording that supplied the stills. Keep non-recipe recordings in the video catalog without creating recipe files.
- Use the recording that supplied the stills as the primary source. Preserve attribution, alternate titles, and the distinction between demonstrated facts, estimates, and adaptations. Leave unknown details unspecified.
- Write steps in cooking order. Include preparation, heat, timing, and observable doneness cues where available. Keep stills aligned with their steps even when the recording shows events out of order.
- Use relative image paths in Markdown and embed the same JPEGs in recipe HTML so the page works offline. Keep the index thumbnails linked to local files. Encode spaces as `%20` in recording links.
- When changing recipe metadata, update affected links, counts, and search terms in both views of `index.html` and the corresponding entries in `catalog.md`. Check `data-key` and `data-tags` alongside the visible text.

### Recipe YAML

When editing recipes, follow [HANDOFF.md](HANDOFF.md) for the schema and complete example. Keep the soup's `recipe.yaml` at the root with ID `tomato-beef-soup`.

- Keep `description` and `detailed_description` consistent with the base yield, structured ingredients, and ordered steps. The detailed description must stand alone.
- Split combined ingredients into separate entries. Preserve numeric ranges and estimate flags. An unspecified quantity is `null` and must never scale to zero.
- Resolve image paths relative to the YAML file and `source.video` relative to `raw_videos/`. Store the literal filename in YAML. Cooking durations use minutes and video timestamps use seconds.

## Coding Conventions

- Follow [EditorConfig](.editorconfig) and the existing style of each file. Pin new development tools and dependencies to exact versions. Use meaningful variable and function names. Preserve offline use and avoid adding runtime dependencies for features the browser already supports.
- Write clear, natural prose in documentation, comments, reviews, and replies. Use familiar words, consistent terminology, and active voice. Name the exact file, field, condition, or error when it matters.
- Explain non-obvious constraints, ordering requirements, or trade-offs in comments. Avoid narrating obvious operations. Update or remove stale comments as the code changes.

## Code Review and Refactoring Guidelines

- Prioritize correctness, security, data integrity, accessibility, and behavioral regressions.
- Preserve existing paths, ordering, and public interfaces unless a change is requested. Check both a standard cookbook recipe and the root soup when changing shared behavior.
- Keep genuinely shared logic in one place and handle exceptions explicitly. Prefer straightforward control flow over premature abstractions.
- Review the complete change against the request and this guide. Provide concrete findings, supporting evidence, and recommended solutions.

## Closing Issues

When asked to close an issue, verify the requirements against the merged changes and current default branch. Summarize the result, link the relevant pull requests and commits, and state what was verified. Explain the reason for any other resolution and link replacement work when applicable.

## PR Descriptions

Use this structure for pull requests and dated task records. Prepend a `# <task title>` heading only for task records. For pull requests, follow the title style of comparable recent commits on the default branch.

Lead with the concrete problem and resulting behavior. Keep the summary aligned with the full change as it evolves. List verification commands or manual checks and their actual outcomes, including failed or skipped checks and the reasons.

```markdown
## Summary

- <Completed change and its purpose>

## Verification

- `<command>` or <manual check> — <outcome or reason skipped>
```
