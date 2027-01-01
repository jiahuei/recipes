"""Checks for the recipe data and the standalone cookbook."""

import base64
import filecmp
import re
import unittest
from collections import defaultdict
from html import unescape
from urllib.parse import quote

import yaml

from generate import ROOT, ingredient_line, validate_recipe


class RecipeTests(unittest.TestCase):
    def setUp(self):
        self.recipe = yaml.safe_load((ROOT / "recipe.yaml").read_text())

    def test_amounts(self):
        """Keep unmeasured ingredients distinct from zero and honor confirmed ranges."""
        self.assertEqual(
            ingredient_line({"item": "Salt", "quantity": None, "unit": None}, True),
            "Salt",
        )
        garlic = dict(item="Garlic", quantity=3, quantity_max=5, unit="clove")
        self.assertIn("about 3–5 cloves", ingredient_line(garlic, True))
        garlic["estimated"] = False
        self.assertEqual(ingredient_line(garlic, True), "Garlic · 3–5 cloves")

    def test_invalid_range(self):
        """Reject ranges with an absent or larger lower bound."""
        for qty in (None, 3):
            with self.subTest(qty=qty), self.assertRaisesRegex(ValueError, "range"):
                self.recipe["ingredients"][0].update(quantity=qty, quantity_max=2)
                validate_recipe(self.recipe, ROOT, 60)

    def test_recipe_tags(self):
        """Require tags and catch a leftover single category during migration."""
        for tags in ([], [" "], "soups"):
            with self.subTest(tags=tags), self.assertRaisesRegex(ValueError, "tag"):
                validate_recipe(dict(self.recipe, tags=tags), ROOT, 60)
        with self.assertRaisesRegex(ValueError, "category"):
            validate_recipe(dict(self.recipe, category="soups"), ROOT, 60)

    def test_timestamps(self):
        """Accept out-of-order stills but reject any timestamp outside the clip."""
        self.recipe["steps"][0]["video_timestamp"] = 41.9
        validate_recipe(self.recipe, ROOT, 42)
        for stamp in (-1, 42):
            with (
                self.subTest(stamp=stamp),
                self.assertRaisesRegex(ValueError, "timestamp"),
            ):
                self.recipe["steps"][0]["video_timestamp"] = stamp
                validate_recipe(self.recipe, ROOT, 42)

    @unittest.skipUnless((ROOT / "raw_videos").is_dir(), "Original recordings are local")
    def test_distinct_recordings(self):
        """Detect identical imports even if the filenames differ."""
        by_size = defaultdict(list)
        for path in (ROOT / "raw_videos").iterdir():
            if path.is_file():
                candidates = by_size[path.stat().st_size]
                for other in candidates:
                    self.assertFalse(
                        filecmp.cmp(path, other, shallow=False), (path, other)
                    )
                candidates.append(path)

    def test_rendered_recipes(self):
        """Match checklists, ordered instructions, offline photos and source links to YAML."""
        for path in [ROOT / "recipe.yaml", *(ROOT / "cookbook").rglob("recipe.yaml")]:
            with self.subTest(path=path.relative_to(ROOT)):
                data = yaml.safe_load(path.read_text())
                if path.parent != ROOT:
                    self.assertEqual(path.parent, ROOT / "cookbook" / data["id"])
                page = path.with_suffix(".html").read_text()
                md = path.with_suffix(".md").read_text()
                lines = re.findall(r'<input type="checkbox" /><span>(.*?)</span>', page)
                self.assertEqual(len(lines), len(data["ingredients"]))
                self.assertEqual(
                    [unescape(line) for line in lines],
                    re.findall(r"^- \[ \] (.+)$", md, re.MULTILINE),
                )
                for index, step in enumerate(data["steps"], 1):
                    self.assertIn(
                        f"{index}. **{step['title']}.** {step['instruction']}", md
                    )
                    self.assertIn(f"<p>{step['instruction']}</p>", unescape(page))
                images = [entry["image"] for entry in [data, *data["steps"]]]
                self.assertEqual(images, re.findall(r"!\[.*?\]\((.*?)\)", md))
                photos = re.findall(r'src="data:image/jpeg;base64,([^"]+)"', page)
                self.assertEqual(len(photos), len(images))
                for image, photo in zip(images, photos):
                    self.assertEqual(
                        (path.parent / image).read_bytes(),
                        base64.b64decode(photo, validate=True),
                    )
                root = "" if path.parent == ROOT else "../../"
                video = root + "raw_videos/" + quote(data["source"]["video"])
                self.assertIn(f"({video})", md)
                self.assertIn(f'href="{video}"', page)
                self.assertIn(f"({root}index.html)", md)
                self.assertIn(f'href="{root}index.html"', page)
                tags = " · ".join(data["tags"])
                self.assertIn(tags, md)
                self.assertIn(tags, unescape(page))

    def test_index_tags(self):
        """Offer each filter once and keep recipe tags identical in both views."""
        index = (ROOT / "index.html").read_text()
        cards = re.findall(r'<article data-tags="([^"]+)"', index)
        rows = re.findall(r'<li data-tags="([^"]+)"', index)
        expected = []
        for path in [ROOT / "recipe.yaml", *ROOT.glob("cookbook/*/recipe.yaml")]:
            tags = yaml.safe_load(path.read_text())["tags"]
            expected.append(" ".join(tag.lower().replace(" ", "-") for tag in tags))
        self.assertCountEqual(map(unescape, cards), expected)
        self.assertCountEqual(map(unescape, rows), expected)
        options = re.findall(r'<option value="([^"]+)"', index)
        self.assertEqual(
            list(map(unescape, options)), sorted(set(" ".join(expected).split()))
        )
