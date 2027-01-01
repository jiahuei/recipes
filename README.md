# Recipes

Download or clone this repository and open [index.html](index.html) in a browser. The 399 recipes include photos, ingredient checklists, cook mode and printable instructions. The [catalog](catalog.md) lists 416 recordings. Video links and regeneration require the original files in `raw_videos/`. Recordings and ZIP archives stay local.

See [QUICKSTART.md](QUICKSTART.md) for development checks, [cookbook conventions](docs/CONVENTIONS.md) for source handling and [AGENTS.md](AGENTS.md) for agent guidelines. The repository setup follows [Lulo’s foundation commit](https://github.com/jiahuei/lulo/commit/1f9d5cda5673e9c77a1e162972a82547a78c1f6e).

## From cooking video to `recipe.yaml`

Write one recipe per distinct dish. When a single recording demonstrates several dishes together, keep their methods on one page as described below. A cook should be able to make the dish from the YAML alone, even if the video skips the prep, shows the finished plate first or leaves out measurements.

[Open the cookbook](index.html) · [Browse the recordings](catalog.md) · [Choose a title](#3-name-the-dish) · [Choose tags](#choosing-tags) · [Tag list](#recipe-tag-list) · [Extract stills](#7-extract-the-stills) · [Ingredient fields](HANDOFF.md#ingredient-fields)

This guide follows [One-Pan Tomato Shrimp Linguine](cookbook/one-pan-tomato-shrimp-linguine/recipe.yaml) from the original reel to its [HTML page](cookbook/one-pan-tomato-shrimp-linguine/recipe.html) and [Markdown recipe](cookbook/one-pan-tomato-shrimp-linguine/recipe.md). The YAML blocks below are excerpts. Use the complete YAML as a starting point for your own dish.

## 1. Choose the recording

1. Search the cookbook for the dish, its main ingredients and the creator. Compare the cooking sequence and finished plate. Different filenames, crops or playback speeds can hide a second capture of the same demonstration.
2. Keep one recording per demonstration. If the recipe already exists, use the recording that supplied its stills. Preserve the exact filename, spaces and extension case.
3. List each recording exactly once. A recipe points to its recording through `source.video`. A clip without a recipe belongs in `other` in [collection.yaml](collection.yaml). If you turn one of those clips into a recipe, remove its `other` entry.

The generator rejects a repeated recording filename. For a clip like the [pork fillet challenge](cookbook/pork-fillet-stir-fries/recipe.yaml), use ingredient groups and distinct step titles for each version. Explain whether the yield covers one version or both and credit each cook.

### Importing a ZIP

The cookbook links directly to extracted MP4 and MOV files in `raw_videos/`. The generator does not unpack ZIPs or read their CSVs. Keeping an archive beside the cookbook leaves both the ZIP and the extracted files on disk.

1. Inspect the archive before extracting. If it includes a CSV, match each `Filename` to an archive entry. Count the actual video entries because the range in the ZIP name can have gaps.
2. Check for duplicates using the footage and any available post links or checksums. Keep the original numbering. The prefixes belong to the source batches, so `03` from `Instagram-Reels-Originals.zip` is honey-lemon chicken, while `003` and `030` from the numbered Reels series are miso soup and cold buckwheat noodles.
3. Extract only new recordings into `raw_videos/`, directly under their original filenames. Leave existing files in place. If the CSV provides `Bytes` and `SHA-256`, verify both against each extracted file.
4. Use the matching row's `Creator` and `Instagram URL` for `source.author` and `source.url`. Check the suggested title and ingredients against the footage.

## 2. Watch once for the dish, then again for the details

Watch the whole clip before writing. On the second pass, pause on the opening title, ingredient cards, package labels, measurements, timers and finished dish. Listen to the narration when available. Check the creator's caption for instructions that the edit skips.

If you can only review sampled frames, or cannot check narration or the post caption, record that limitation in the import summary. When a gap affects how to cook the dish, explain the suggested ingredient or technique in `notes` and mark inferred amounts as estimates.

Keep a short list of **what the source shows**, **what you inferred** and **what you changed**. Record the time of each useful frame. Here's how that works for the linguine reel.

| Evidence | What to write |
| --- | --- |
| The opening card includes the series name, episode number and 懶人茄汁義大利麵. | Keep the dish name in `native_title`. Drop the series and episode text. |
| At 8.5 seconds the cook introduces herself as 金髮煮飯女參拾. | Preserve that spelling in `source.author`. |
| The packet says linguine. Five shrimp and one tomato are visible. The pasta is never weighed. | Mark the two counts as confirmed and the 100 g pasta portion as estimated. |
| Two seasonings appear without labels. | Identify salt and optional garlic powder as suggestions in `notes`. |
| The cook starts a 10-minute timer at the boil. | Start the timer at the same point in the instructions. Allow extra time for heating and reducing the sauce. |

Prefer explicit measurements from the creator. A viewer's comment, the size of a bowl or a similar recipe can inform an estimate. If the evidence conflicts, explain the choice in `notes` and avoid claiming more precision than the recording gives.

## 3. Name the dish

- **`title`** is the main cookbook heading. Use a concise name an English-speaking cook would search for. Keep the creator's title if it works well. Add the cut, technique or accompaniment when it distinguishes the recipe. Check the footage before adopting a filename. The “creamy” linguine gets its texture from butter and pasta water.
- **`native_title`** is the dish's name in the original language and script. Prefer the name the cook writes or says. Preserve spelling, accents and the source's choice of script. Trim hashtags, praise, episode labels and promotional wording. A shorter, idiomatic name is appropriate when it still identifies the dish accurately. If the only alternative is another English title, the same name again, or a guess based on cuisine, use `null`.
- **`romanized_title`** gives the same name in Latin letters. Preserve the pronunciation. For Mandarin, follow the collection's spaced, title-case Pinyin without tone marks. For other languages use an established romanization, such as `Jjimdak` for 찜닭. Use `null` when the name already uses Latin letters or the reading is uncertain.

| Cookbook title | `native_title` | `romanized_title` | Reason |
| --- | --- | --- | --- |
| [Garlic Confit Carbonara](cookbook/golden-garlic-egg-pasta/recipe.yaml) | `null` | `null` | The creator's English title works as the main heading. |
| [Red Wine–Braised Beef Cheek with Potato Purée](cookbook/red-wine-beef-cheek/recipe.yaml) | Guancia di manzo brasata al vino rosso | `null` | This edited Italian name describes the braise. The caption's “con il purè perfetto” praises the side dish. |
| [Spanish Garlic Shrimp](cookbook/spanish-garlic-shrimp/recipe.yaml) | 西班牙蒜香蝦 | Xi Ban Ya Suan Xiang Xia | The reel names the dish in Chinese. The cuisine is Spanish. |
| [Tomato Beef Soup](recipe.yaml) | 罗宋汤 | Luo Song Tang | The Chinese name, its pronunciation and the English title each help readers find the dish. |

All three fields are searchable. Use `source` for the creator's credit and `notes` for any important context about the original wording.

## 4. Create the directory and record the source

Create `cookbook/<id>/recipe.yaml` with an adjacent `images/` directory. Choose a unique ID made of lowercase letters, digits and single hyphens. Match the directory name to the ID. **Keep the ID and path stable when changing the title or tags.** The original [Tomato Beef Soup](recipe.yaml) stays at the root with its `recipe-images/` directory.

```yaml
id: one-pan-tomato-shrimp-linguine
title: One-Pan Tomato Shrimp Linguine
native_title: 懶人茄汁義大利麵
romanized_title: Lan Ren Qie Zhi Yi Da Li Mian
cuisine: null
tags: [pasta, linguine, seafood, shrimp, prawn, udang, tomato, one-pan]

source:
  author: 金髮煮飯女參拾
  video: 04-Creamy-Tomato-Shrimp-Pasta-DY_6VYfMhW1.mp4
  url: https://www.instagram.com/reel/DY_6VYfMhW1/
```

- Use the literal filename in `source.video`. The generator adds the directory and encodes spaces in links. Credit a creator or handle you can verify. Use the original post URL when known.
- Leave unknown author, URL, cuisine and alternate titles as unquoted `null`. Optional `source.note` appears in the recording catalog. Put supporting links, such as cooking guidance, in a separate top-level `references` mapping from label to URL.
- Indent with two spaces per level. Quote short strings containing a colon followed by a space or a literal `#` that could start a YAML comment. Keep numbers and booleans unquoted.

### Choosing tags

Give each recipe at least one tag. Both views of the [cookbook](index.html) filter by whole tags. Include both a broad tag like `pasta` and a specific one like `linguine` so readers can find the dish either way. Selecting `shrimp` and typing `tomato` in the search box narrows the results further.

1. **Start with the dish.** Choose a dish type, its main ingredients and any method or equipment a cook might filter by. Use `one-pan` for the linguine because the pasta cooks in the sauce. Search already covers the ingredient list, so you can skip incidental seasonings and garnishes.
2. **Reuse the [tag list](#recipe-tag-list).** Copy the exact spelling, including singular or plural forms. Use lowercase and join words with hyphens. Keep `short-ribs` together as one tag. List each tag once.
3. **Include Malaysian names.** Add `shrimp`, `prawn` and `udang` together so all three filters find the same recipes. Other useful pairs include `eggplant` and `brinjal`, `scallion` and `spring-onion`, and `squid` and `sotong`. Reserve `cili-padi` for bird’s eye chillies.
4. **Add a new tag when it helps someone find the dish.** Check similar recipes for the same term and add it where it applies. Keep the recipe ID and directory unchanged. Update the list below when a tag enters or leaves the collection, then [rebuild and review](#8-rebuild-and-review) both views.

## 5. Set the base yield, times and ingredients

Choose one batch size and use it throughout. Keep **cooking durations in minutes** and **positions in the recording in seconds**. A 40-second reel can show a 15-minute cooking process.

```yaml
servings: 1
time:
  prep_minutes: 5
  cook_minutes: 15
  resting_minutes: 0
  marinating_minutes: 0

estimated:
  quantities: true
  servings: true
  time: true

ingredients:
  - item: Shrimp
    quantity: 5
    unit: null
    preparation: Peeled and deveined
    notes: Large, raw
    estimated: false
  - item: Linguine
    quantity: 100
    unit: g
    notes: Dry
```

- Set the three `estimated` flags independently. For mixed evidence, use `quantities: true` and override each confirmed amount with `estimated: false`. The checklist adds “about” to estimated numbers.
- Give every ingredient its own `item`, `quantity` and `unit`. Split “1 tbsp each soy sauce and rice wine” into two entries. Use `1.5` for 1½, singular units such as `clove`, and `unit: null` for a count. For salt to taste, set both quantity and unit to `null` and put “To taste” in ingredient `notes`.
- For 3–5 cloves, use `quantity: 3`, `quantity_max: 5` and `unit: clove`. Keep `preparation` and `variety` separate from the item name. Use `group` to distinguish portions used in different components, such as [cornstarch in the coating and glaze](cookbook/honey-lemon-glazed-chicken-thighs/recipe.yaml).
- Use a positive number for `servings`. For a batch such as [three cooking oils](cookbook/three-aromatic-cooking-oils/recipe.yaml), set `servings: null`, give a `yield_label` and explain the yield in the prose.
- Use `0` for an absent phase and `null` for an unknown duration. Keep time ranges in the prose and use the upper bound for planning. For [a rice cooker cycle](cookbook/chicken-cabbage-rice/recipe.yaml), pair `cook_minutes: null` with the top-level field `cook_label: 1 cycle`.

## 6. Write the method in cooking order

Write `description` as a one- or two-sentence preview. Use `>-` to fold wrapped lines into one paragraph. For `detailed_description`, use `|-` and separate paragraphs with blank lines. The linguine recipe opens with the yield, timing and limits of the evidence.

```yaml
description: >-
  Linguine simmers with shrimp, onion and fresh tomato in one skillet. Crush the softened tomato into the buttery cooking liquid for a silky sauce.


detailed_description: |-
  For one generous serving, allow about 5 minutes of prep and 15 minutes of
  cooking. The reel shows five large shrimp and one tomato, and the cook starts
  a 10-minute timer when the water boils. The yield, overall times and other
  amounts are estimates. This version uses salt and a little optional garlic
  powder for the two seasonings shown without labels.
```

Continue the full method through serving. Give ingredient amounts as you use them. Name the equipment, heat, timing and visible signs of doneness. Explain why the order matters when it affects the result. Someone reading only `detailed_description` should be able to cook the dish.

Give each step a short action title, an instruction and a matching still. Include `duration_minutes` when known. Put the steps in the order a cook needs them. The [aglio e olio recipe](cookbook/spaghetti-aglio-e-olio/recipe.yaml) starts with boiling pasta, then toasting garlic. Its first two stills come from 13 seconds and 2 seconds respectively.

The third linguine step shows how the timing fields work together. The still at 20 seconds shows the water going in. The 10 minutes of cooking begin once it boils.

```yaml
image: images/cover.jpg
image_alt: Glossy strands of linguine lifted from a skillet of tomato sauce and curled shrimp.
cover_timestamp: 30

steps:
  - title: Cover and simmer
    instruction: >-
      Pour in the water, cover and bring to a boil over medium-high heat. Lower the heat to a steady simmer and start the 10-minute timer. To keep the shrimp tender, lift them onto a clean plate once pearly and opaque and cover the pan again.


    duration_minutes: 10
    image: images/step-3.jpg
    image_alt: Water pouring from a metal bowl into the skillet of dry pasta and shrimp.
    video_timestamp: 20

notes:
  - The recording keeps the shrimp in the skillet. Taking them out as soon as they turn pearly and opaque helps keep them tender while the sauce reduces.
```

Recipe-level `notes` is a list of strings. Explain changes that affect the result, including omitted or added steps. Keep the full method, ingredient list and numbered instructions consistent. The generator renders each separately.

## 7. Extract the stills

Use a clear cover photo and one frame per step from the same recording. Pick frames that show useful changes in texture, color or arrangement. Crop out controls and captions where possible. Describe what a cook can see in `image_alt`.

Run these examples from the collection root with FFmpeg installed. They write previews to a new temporary directory and leave the cookbook untouched.

```sh
video='raw_videos/04-Creamy-Tomato-Shrimp-Pasta-DY_6VYfMhW1.mp4'
preview=$(mktemp -d)
ffprobe -v error -show_entries stream=codec_type,width,height:format=duration -of json "$video"

ffmpeg -v error -ss 30 -i "$video" -frames:v 1 \
  -vf 'crop=1080:810:0:510,scale=960:720:flags=lanczos' -q:v 2 "$preview/cover.jpg"
ffmpeg -v error -ss 20 -i "$video" -frames:v 1 \
  -vf 'crop=720:360:0:886,scale=800:400:flags=lanczos' -q:v 2 "$preview/step-3.jpg"
printf 'Review the stills in %s\n' "$preview"
```

Adjust `-ss` and `crop=width:height:x:y` for each shot. The examples use a 960 × 720 cover and an 800 × 400 step photo. Check each crop, then save the chosen JPEGs as `images/cover.jpg`, `images/step-1.jpg` and so on beside the YAML. Use relative paths and the lowercase `.jpg` extension.

Record the seek positions in `cover_timestamp` and each `video_timestamp`. Fractions are fine. Each position must be at least zero and less than the clip duration. If a position is unknown, omit it. Markdown shows the still times only when the cover and every step have timestamps.

## 8. Rebuild and review

To rebuild, put all cataloged recordings in `raw_videos/`. Use Python 3.10 or later and make sure `ffprobe` is on your PATH. Install the dependencies once in your Python environment, then run the build and checks from the collection root.

```sh
python3 -m pip install -r requirements.txt
python3 generate.py
python3 generate.py --check
python3 -B -m unittest -v
```

[The generator](generate.py) writes `recipe.html`, `recipe.md`, [index.html](index.html) and [catalog.md](catalog.md). Make corrections in the YAML and rebuild. The `--check` command reports invalid sources and stale outputs without writing files.

- [ ] Read the full method on its own. Check every amount, timing cue, source credit and adaptation against the recording and checklist.
- [ ] Open both formats. Check the stills, step order and links to the recording. Try the checklist, cook mode and print preview offline.
- [ ] Filter both index views by tag and search by title and ingredient. Try the native name and romanization when present. Confirm one recipe card and one recording row for the new dish.
- [ ] For a batch, account for every archive video, including duplicates skipped and any files left for review. Check that each new recording appears once in the catalog and that only recipe pages add gallery cards. Compare the changes in both totals with the import summary.

## Recipe tag list

These are the 173 distinct tags in the recipe YAML files, grouped here for easy lookup. A recipe’s `tags` list can include terms from any row. The cookbook builds its filter options from the YAML and displays hyphens as spaces.

| Group | YAML tags |
| --- | --- |
| Meals and dish types | `bisque`, `breakfast`, `curry`, `dessert`, `fried-rice`, `laksa`, `meatballs`, `pantry`, `salad`, `side-dish`, `soup`, `stew` |
| Drinks | `coffee`, `drinks`, `tea` |
| Pasta | `calamarata`, `gnocchi`, `linguine`, `mafaldine`, `orzo`, `pasta`, `spaghetti`, `tagliatelle` |
| Rice, noodles and bread | `bread`, `buckwheat`, `glass-noodles`, `noodles`, `rice`, `rice-cakes`, `rice-paper`, `risotto`, `suhun`, `tang-hoon`, `udon` |
| Meat and poultry | `beef`, `brisket`, `chicken`, `chicken-breast`, `chicken-thighs`, `chorizo`, `drumsticks`, `lamb`, `pork`, `pork-belly`, `pork-fillet`, `pork-tenderloin`, `short-ribs`, `steak`, `tendon` |
| Fish and seafood | `anchovies`, `clams`, `cod`, `fish`, `mussels`, `prawn`, `sablefish`, `salmon`, `sea-bass`, `sea-bream`, `seafood`, `shrimp`, `snapper`, `sotong`, `squid`, `udang` |
| Eggs, beans and plant proteins | `black-beans`, `cannellini-beans`, `edamame`, `eggs`, `seitan`, `tauhu`, `tofu` |
| Leafy greens and sprouts | `arugula`, `bok-choy`, `cabbage`, `chinese-cabbage`, `lettuce`, `pak-choy`, `rocket`, `spinach`, `taugeh` |
| Other vegetables and mushrooms | `brinjal`, `broccoli`, `capsicum`, `carrot`, `cucumber`, `daikon`, `eggplant`, `luffa`, `mushrooms`, `petola`, `potato`, `shiitake`, `tomato`, `white-radish` |
| Fruit and berries | `apple`, `citrus`, `goji-berries`, `lemon`, `limau-kasturi`, `wolfberries` |
| Herbs and aromatics | `chili`, `chilli`, `cilantro`, `cili-padi`, `coriander`, `curry-leaves`, `daun-kari`, `garlic`, `ginger`, `leek`, `lemongrass`, `onion`, `oregano`, `scallion`, `serai`, `shallot`, `spring-onion` |
| Sauces, seasonings and stocks | `belacan`, `capers`, `dashi`, `gochugaru`, `gochujang`, `kicap`, `kimchi`, `kombu`, `miso`, `sambal`, `seaweed`, `sesame`, `shell-stock`, `smoked-paprika`, `soy-sauce` |
| Dairy, fats and oils | `butter`, `chicken-fat`, `cooking-oil`, `cream`, `lard`, `mozzarella`, `olive-oil`, `parmesan`, `prawn-oil`, `shrimp-oil` |
| Other pantry ingredients | `caramel`, `coconut-milk`, `honey`, `peanut-butter`, `red-wine`, `santan`, `white-wine` |
| Cooking methods | `baked`, `braised`, `broiled`, `chilled`, `fried`, `grilled`, `marinated`, `pan-fried`, `pan-seared`, `poached`, `salt-crust`, `steamed`, `stir-fry` |
| Equipment | `air-fryer`, `clay-pot`, `microwave`, `rice-cooker`, `stainless-steel` |
| Meal planning and diet | `dairy-free`, `make-ahead`, `one-pan`, `one-pot`, `vegan` |
