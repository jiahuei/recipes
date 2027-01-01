# Cookbook conventions

## From a recording to a recipe

- Keep one recipe per distinct dish. Compare the ingredients, cooking sequence and finished dish before importing a second capture. Use the recording that supplied the stills.
- Give each recipe a stable, lowercase, hyphenated ID. A title correction should leave existing links intact.
- Account for each recording once in the catalog. A recording without a recipe gets a catalog entry only.
- Preserve creator credit, the original title and its script when known. Distinguish what the cook demonstrated from estimated quantities, inferred timing and adaptations.
- Write the method in cooking order, even when the recording opens with the finished dish. Include the yield, preparation, heat and visible signs of doneness. Match each still to its step.

## Recipe data

Treat `recipe.yaml` as the source for the Markdown and HTML versions. Keep the standalone method, ingredient list and steps consistent at the same yield.

- Give each ingredient its own entry. Preserve ranges and flag estimates. Use `null` for an unspecified quantity. For example, salt to taste stays unmeasured when the serving count doubles.
- Record cooking durations in minutes and positions in the source video in seconds. A frame at 20 seconds can illustrate the start of a 10-minute simmer.
- Store the exact recording filename in `source.video`, including spaces and extension case. Resolve it from `raw_videos/` and encode spaces as `%20` in links. Resolve image paths from the recipe’s directory.

## Offline use and privacy

- Keep original recordings, import archives and private metadata local. Preserve the original files and filenames. Use synthetic or appropriately licensed fixtures for public tests.
- Review stills and generated pages before sharing them. A standalone HTML file can contain the full image even when the JPEG is absent from the commit.
- Link local JPEGs from Markdown and embed the same bytes in the standalone HTML. Keep thumbnails local. Opening the cookbook directly from disk should work without a server or network connection.
- Keep the gallery and recording catalog consistent when editing titles, search terms or links. Check the count of distinct dishes separately from the count of recordings.
