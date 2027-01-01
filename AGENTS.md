# Guide for AI agents

This guide applies to agents working on Recipes, an offline cookbook and recording catalog. It adapts the [Lulo workflow](https://github.com/jiahuei/lulo/blob/1f9d5cda5673e9c77a1e162972a82547a78c1f6e/AGENTS.md) to recipe authoring and offline use.

## Project layout

- [README.md](README.md) describes the project and what is available in this checkout.
- [QUICKSTART.md](QUICKSTART.md) gives the development commands. Check the [lint workflow](.github/workflows/lint.yml) for the exact tools and versions.
- [Cookbook conventions](docs/CONVENTIONS.md) cover recipe data, attribution, recordings and offline pages. Read them before editing recipes or adding generation code.

This foundation contains documentation and tooling. Update this guide and the quickstart when adding the generator, recipe sources and tests. Keep the repository usable without access to private recordings.

## Core principles

- **Find the cause.** Reproduce defects and trace the failing behavior to its source. For a rendering defect, check the data, generator and shared template before changing the output.
- **Keep changes small.** Reuse existing patterns, the standard library, native browser features and installed dependencies before adding new code.
- **Validate the approach.** Identify the required outcome and the behavior to preserve. Resolve uncertain behavior through authoritative documentation or a focused experiment. Derive checks from the outcome.
- **Check shared data.** Trace a change through both recipe formats, the gallery and the recording catalog. Preserve ordering, public links and the difference between unknown and measured values.
- **Discuss speculative work first.** Before adding complexity for an unlikely edge case, describe the evidence, impact, maintenance cost and simpler alternative. Get agreement before expanding scope.
- **Simplify after implementation.** Review the full change. Remove unnecessary branches and abstractions when behavior stays the same. Explain the trade-offs when simplification changes behavior.

## Workflow

### Planning and review

- Inspect the relevant files, `git status` and both staged and unstaged diffs before editing. Preserve existing work.
- Write a concise plan for non-trivial changes. Proceed with clear, low-risk work. Ask for clarification when ambiguity materially affects behavior, content, data, security or architecture.
- Revisit the plan when evidence changes. Keep independent reviews focused and avoid overlapping edits. Ask reviewers to check correctness and look for simpler existing solutions.
- Keep implementation, publication and deployment separate. Create branches, commit, push, open pull requests or use destructive Git operations only when requested.

### Task records

- Keep records under `tasks/` local. Git and Prettier ignore that directory.
- Use `tasks/todo.md` for substantial work when persistent tracking helps. Mark items complete as you go. Skip the checklist for routine changes.
- At the end of each task, write `tasks/YYYY-MM-DD-<task-name>.md` using the completion date, a short lowercase hyphenated name and the [PR description format](#pr-descriptions).
- Keep only durable, project-specific lessons in `tasks/lessons.md`. Leave out private details and one-off preferences.

### Verification

Start with the affected files, then run the checks in [QUICKSTART.md](QUICKSTART.md) from the repository root. Match CI’s Node.js and Prettier versions. Check relative links, examples and commands. Format only files involved in the change.

When adding cookbook functionality, include checks for the affected behavior.

- **Sources.** Validate unique IDs, required fields, ingredient ranges, estimates, media paths and timestamps. Check that each recording appears once, including recordings without recipes.
- **Generation.** Edit YAML and shared templates, regenerate the outputs and check that a second run leaves them unchanged. Compare the yield, amounts, instructions, credit and stills across Markdown and HTML.
- **Links and media.** Resolve local links from their containing file and decode URL escapes. Compare linked JPEGs with the bytes embedded in HTML. Keep original recordings unchanged and local.
- **Offline pages.** Open the files directly in a browser. Exercise search, filters, empty results and reset in both views. Try the ingredient checklist, cook mode, keyboard navigation, narrow layouts and print preview.

Add regression tests for reproducible defects and document the intent of each test. Run public CI with synthetic or appropriately licensed fixtures. Keep private media and large embedded assets out of command output.

Fix failures introduced by the change. Report pre-existing failures and unavailable checks with the command and reason. Review the final diff and update affected documentation before handing off.

## Coding conventions

- Follow [EditorConfig](.editorconfig) and the style of the file. Use clear names and direct control flow. Keep shared logic in one place and handle exceptions explicitly.
- Explain non-obvious constraints, ordering and trade-offs in comments. Remove stale comments. Write natural prose using familiar cooking terms.
- Keep reading and navigating the cookbook independent of network services. Preserve keyboard access and useful image descriptions.
- Pin new development tools and dependencies to exact versions. Document the commands that use them.

## Code review and closing issues

Prioritize correctness, privacy, data integrity, accessibility and behavioral regressions. Give a concrete trigger, impact and recommended fix for each finding.

When asked to close an issue, verify its requirements on the current default branch. Link the relevant merged pull requests and commits and summarize what was checked. For another resolution, explain the reason and link replacement work when applicable.

## PR descriptions

Follow the title style of comparable recent commits on the default branch. Lead with the problem and resulting behavior. Keep the summary aligned with the complete diff. List actual outcomes, including failed or skipped checks and their reasons. Prepend a `# <task title>` heading only for dated task records.

```markdown
## Summary

- <Completed change and its purpose>

## Verification

- `<command>` or <manual check> — <outcome or reason skipped>
```
