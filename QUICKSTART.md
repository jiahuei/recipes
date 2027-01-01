# Development setup

Use Node.js 24 with npm. Run the commands from the repository root. The first run needs npm registry access unless Prettier 3.8.3 is already cached.

## Check a change

```sh
npx --yes prettier@3.8.3 --check '**/*.md' '.github/**/*.yml' .prettierrc
git diff --check
```

The [lint workflow](.github/workflows/lint.yml) runs the Prettier command on pushes to every branch with read-only access to repository contents. It checks Markdown, workflow YAML and the Prettier configuration. Run `git diff --cached --check` locally to check staged changes for whitespace errors.

Use the same version to fix formatting. This example formats the two guides. Replace the paths with the files you changed.

```sh
npx --yes prettier@3.8.3 --write QUICKSTART.md docs/CONVENTIONS.md
```

[Prettier](.prettierrc) preserves prose wrapping. [EditorConfig](.editorconfig) sets two spaces for YAML and four for Python. [Prettier’s exclusions](.prettierignore) keep local task records and generated cookbook pages out of formatting checks.

## Working with the cookbook

This checkout has no cookbook to build or tests to run yet. Documentation checks require no recordings. See the [cookbook conventions](docs/CONVENTIONS.md) for how to handle source material.

When adding the generator, document its dependencies, build command and checks here. Keep checks that require private media separate from the checks a fresh checkout can run.
