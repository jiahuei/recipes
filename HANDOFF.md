# Recipe YAML handoff

For a worked example of reviewing a video, choosing titles and extracting stills, see [From cooking video to recipe.yaml](README.md).

## Using the cookbook

Open [index.html](index.html) directly in a browser. Each recipe includes an ingredient checklist, cook mode, a printable layout and a collapsible full method. Its HTML embeds the JPEGs and fonts for offline use. The [catalog](catalog.md) lists 416 recordings, one for each of the 399 recipes and 17 other recordings.

Each `recipe.yaml` is the editable source for its HTML page, Markdown file and catalog entries. Edit [collection.yaml](collection.yaml) for the featured recipe order and the titles and categories of recordings without recipes. The remaining recipes appear alphabetically. Keep one recording per demonstration, using the capture that supplied the stills.

## Regeneration

Reading the cookbook requires only a browser. See [QUICKSTART.md](QUICKSTART.md) for tests that run without recordings. To rebuild it, supply all original recordings in `raw_videos/` and use Python 3.10 or later with the packages in [requirements.txt](requirements.txt) and `ffprobe` from FFmpeg on your `PATH`. From the collection root, run the following commands in your Python environment.

```sh
python3 -m pip install -r requirements.txt
python3 generate.py
python3 generate.py --check
python3 -B -m unittest -v
```

[generate.py](generate.py) validates the sources and resolves every recording before writing changed pages. It uses the shared [templates](templates/) to render each `recipe.md` and `recipe.html`, plus `catalog.md` and `index.html`. The `--check` option validates the sources and reports missing or stale outputs without writing. The tests check the displayed ingredients and steps, embedded photos, video links, duplicate files and validation rules.

When adding a recipe, create its directory and JPEGs, copy the structure of a similar YAML file and supply the exact recording filename. If you are turning a catalog-only entry into a recipe, remove that entry from `other` in `collection.yaml`. Each recording must have exactly one entry across these sources.

## Directory structure

Paths are relative to the directory containing this guide. Each recipe directory sits directly inside `cookbook/` except for the original soup at the collection root.

```text
recipes/
├── HANDOFF.md
├── generate.py                        Validator and page generator
├── test_generate.py                   Data and rendering checks
├── requirements.txt                   Python dependencies for generation
├── templates/                         Page layouts, fonts and font license
├── collection.yaml                    Featured IDs and non-recipe recordings
├── index.html                         Searchable cookbook and video catalog
├── catalog.md                         Recording-to-recipe mapping
├── raw_videos/                        Original files, with names unchanged
│   ├── ScreenRecording_09-16-2026 00-54-28_1.MP4
│   └── ...
├── cookbook/
│   ├── spaghetti-aglio-e-olio/
│   │   ├── recipe.yaml
│   │   ├── recipe.html
│   │   ├── recipe.md
│   │   └── images/
│   │       ├── cover.jpg
│   │       ├── step-1.jpg
│   │       ├── step-2.jpg
│   │       └── ...
│   └── ...
├── recipe.yaml                        Tomato Beef Soup
├── recipe.html
├── recipe.md
└── recipe-images/
    ├── tomato-beef-soup.jpg
    ├── brown-beef.jpg
    ├── soften-onion.jpg
    ├── layer-beef.jpg
    ├── braise.jpg
    └── potatoes.jpg
```

- The standard path is `cookbook/<id>/recipe.yaml`. The folder name must match the lowercase, hyphenated ID.
- The original [Tomato Beef Soup](recipe.md) lives at the root. Keep its YAML there with ID `tomato-beef-soup` to preserve existing links.
- Resolve `image` and `steps[].image` relative to the YAML file. Use the actual filenames. Embed the same JPEGs in HTML and link them by relative path in Markdown.
- Resolve `source.video` relative to the collection’s `raw_videos/` directory. Store the exact filename, including spaces and extension case. Use the recording that supplied the stills. Check for duplicate captures before adding a file.

## Recipe descriptions

Every recipe has two required text fields.

- `description` is a one- or two-sentence summary suitable for a recipe preview.
- `detailed_description` is a complete, standalone account of how to make the dish. Write natural paragraphs in cooking order. Include the yield, ingredients and amounts, preparation, equipment, heat, timing, doneness cues and serving instructions. Explain why the order matters when it affects the outcome. Identify estimates and adaptations. A cook should be able to follow this field without opening the video or reading the numbered steps.

Use YAML’s `|-` block style for `detailed_description` to preserve paragraph breaks. The prose describes the base yield. Keep it consistent with the structured ingredients and steps when editing. Use the numeric fields for scaling and shopping lists.

## Complete example

See the [complete Tomato Beef Soup YAML](recipe.yaml) and its [HTML](recipe.html) and [Markdown](recipe.md) outputs. [Spaghetti Aglio e Olio](cookbook/spaghetti-aglio-e-olio/recipe.yaml) shows the standard directory layout and steps whose timestamps differ from cooking order.

### Presentation fields

- `cover_timestamp` records the position of the cover still in seconds. When it and all step timestamps are available, Markdown lists the stills in page order. The existing timestamps are approximate.
- Optional `image_alt` on the recipe or step describes the photo. The default uses the recipe and step titles.
- `source.note` adds a short note to the recording row in both catalogs. `references` maps link labels to supporting URLs, separate from the original video.
- For a rice cooker, use `cook_label: 1 cycle` alongside `time.cook_minutes: null`. For a batch recipe, use a label such as `yield_label: 3 oils` alongside `servings: null`. These labels describe the yield or cycle without turning an unknown value into a number.

## Ingredient fields

Keep one ingredient per entry. Split combined lines such as “salt and black pepper” and “1 tbsp each soy sauce and rice wine” into separate entries. In the second example, each entry gets its own quantity of `1` and unit of `tbsp`.

| Field          | YAML type       | Required | Meaning                                                                    |
| -------------- | --------------- | -------- | -------------------------------------------------------------------------- |
| `item`         | string          | Yes      | Ingredient name, without amounts or preparation                            |
| `quantity`     | number or null  | Yes      | Base amount, or the lower end of a range                                   |
| `unit`         | string or null  | Yes      | Singular measurement unit, or null for a simple count or unmeasured amount |
| `quantity_max` | number          | No       | Upper end of a range in the same unit                                      |
| `preparation`  | string          | No       | What to do to the ingredient before or during cooking                      |
| `variety`      | string          | No       | Specific type, cultivar or variety                                         |
| `group`        | string          | No       | Recipe component, such as marinade, sauce or garnish                       |
| `optional`     | boolean         | No       | Defaults to false                                                          |
| `alternatives` | list of strings | No       | Substitutes that work in the same quantity                                 |
| `notes`        | string          | No       | Buying, seasoning or substitution guidance                                 |
| `estimated`    | boolean         | No       | Overrides the recipe-level `estimated.quantities` flag for this ingredient |

Use numbers such as `1.5` for fractions. Prefer consistent units such as `g`, `kg`, `ml`, `l`, `tsp`, `tbsp`, `cup`, `clove`, `stalk` and `slice`. Keep approximate amounts distinguishable from quantities stated in the recording. A null quantity means the amount is unspecified. Never scale it as zero.

```yaml
ingredients:
  - item: Garlic
    quantity: 3
    quantity_max: 5
    unit: clove
    preparation: Minced
    group: Marinade

  - item: Sesame oil
    quantity: 1.5
    unit: tbsp
    group: Marinade
    estimated: false

  - item: White wine
    quantity: 100
    unit: ml
    alternatives:
      - Chicken stock

  - item: Parsley
    quantity: null
    unit: null
    group: Garnish
    optional: true
    notes: A few leaves, to taste
```

## Conventions across the collection

- **Identity and attribution.** Keep each `id` unique and stable. Use `null` for unknown source details, cuisine or unavailable alternate titles. Use a list of strings for recipe-level `notes`.
- **Tags.** Use a nonempty list of distinct lowercase strings. Join words with hyphens and keep each concept together, as in `pork-belly` or `stir-fry`. Both index views match whole tags. Include common Malaysian names as separate tags alongside the original terms, such as `shrimp`, `prawn` and `udang`. Use `cili-padi` specifically for bird’s eye chillies. Include broad and specific tags when both help readers, such as `rice` and `risotto`. Recordings without recipes keep their `category` in [collection.yaml](collection.yaml).
- **Yield.** Use a numeric `servings` value for portions. For a preparation such as the three cooking oils, use `servings: null` and explain the batch yield in `detailed_description` and `notes`. Use `group` to separate the three preparations.
- **Time.** Use minutes for all cooking durations. Use `0` for an absent phase and `null` for an unknown duration. For a rice cooker cycle, keep `cook_minutes: null` and describe the cycle in the instructions. Keep any time range in the text and use the upper end for planning when a single numeric duration is needed.
- **Steps.** Keep steps in cooking order. Each needs a `title` and `instruction`. Use `duration_minutes` when known. The optional `video_timestamp` is the still’s position in seconds from the beginning of the source recording. It can be fractional and can differ from cooking order.
- **Estimates.** Set the three recipe-level flags independently. If some ingredient quantities are inferred, set `estimated.quantities: true` and mark confirmed exceptions with `estimated: false`. Preserve any changes to the demonstrated method in the prose and notes.

## Migration checks

1. Match each distinct recipe to its source recording in [catalog.md](catalog.md). Confirm that each recording appears once and that the gallery and catalog counts agree with the source files.
2. Parse each YAML file and check that the ID is unique, both descriptions are present, each ingredient has the three required keys, and every numeric range has an upper bound at least as large as its lower bound.
3. Confirm each referenced image and video exists. Check that timestamps fall within the source clip.
4. Compare the detailed prose, ingredient quantities, instructions and estimates with the existing recipe and recording. Verify that both rendered formats agree and the HTML still works offline.
