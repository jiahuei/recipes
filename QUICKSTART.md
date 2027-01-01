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

## GitHub Pages

Select **GitHub Actions** under **Settings → Pages → Build and deployment → Source**. The `github-pages` environment must allow deployments from `main` and same-repository pull requests.

The [deployment workflow](.github/workflows/deploy.yml) publishes `main` at the site root and each open same-repository PR at `pr-preview/<number>/`. After deployment, it updates one comment per PR with the preview link and commit. Closing the PR removes the preview and updates the comment. Video links still require a local copy of the cookbook and recordings.

Run `node --test tests/pages-preview.test.cjs` to check packaging and comment updates locally.

## Working with the cookbook

Open [index.html](index.html) from disk to browse the recipes. The pages and stills work offline. Original recordings and import archives stay on your machine. See the [cookbook conventions](docs/CONVENTIONS.md) before working with source material.

### Check a fresh checkout

Use Python 3.10 or later in a virtual environment.

```sh
python3 -m pip install -r requirements.txt
python3 -B -m unittest -v
```

The tests check the source data, tags, generated recipes, embedded photos and links. The duplicate recording test skips when `raw_videos/` is absent.

### Rebuild with the original recordings

Put all cataloged recordings in `raw_videos/` with their exact filenames. Install FFmpeg with `ffprobe` on your PATH. Both generator commands read the recordings to check durations and verify catalog coverage.

```sh
python3 generate.py
python3 generate.py --check
python3 -B -m unittest -v
```

See [the handoff](HANDOFF.md) for the YAML schema and [the authoring guide](README.md#from-cooking-video-to-recipeyaml) for a worked example.
