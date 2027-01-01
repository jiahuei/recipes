"""Build the offline cookbook and both catalogs from the YAML sources."""

import argparse
import base64
import math
import re
import subprocess
from pathlib import Path
from urllib.parse import quote

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

ROOT = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def text(value):
    return isinstance(value, str) and bool(value.strip())


def video_seconds(path):
    result = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(path),
        ],
        text=True,
    )
    return float(result)


def validate_recipe(r, directory, duration):
    for name in ("native_title", "romanized_title", "cuisine"):
        require(r[name] is None or text(r[name]), f"Invalid {name}")
    for field in ("title", "description", "detailed_description", "image"):
        require(text(r[field]), f"Missing {field}")
    for name in ("tags", "notes"):
        require(
            isinstance(r[name], list) and all(map(text, r[name])), f"Invalid {name}"
        )
    require(r["tags"], "At least one tag is required")
    require("category" not in r, "Use tags instead of category")
    for name in ("author", "url"):
        require(
            r["source"][name] is None or text(r["source"][name]),
            f"Invalid source.{name}",
        )
    for name in ("quantities", "servings", "time"):
        require(type(r["estimated"][name]) is bool, f"Invalid estimated.{name}")
    require(
        r["servings"] is None or (number(r["servings"]) and r["servings"] > 0),
        "Invalid servings",
    )
    for name in (
        "prep_minutes",
        "cook_minutes",
        "resting_minutes",
        "marinating_minutes",
    ):
        value = r["time"][name]
        require(value is None or number(value), f"Invalid time.{name}")

    require(
        isinstance(r["ingredients"], list) and r["ingredients"], "Missing ingredients"
    )
    for i, ingredient in enumerate(r["ingredients"], 1):
        name = f"Ingredient {i}"
        require(text(ingredient["item"]), f"{name} needs an item")
        qty = ingredient["quantity"]
        require(qty is None or number(qty), f"{name} has an invalid quantity")
        require(
            ingredient["unit"] is None or text(ingredient["unit"]),
            f"{name} has an invalid unit",
        )
        if "quantity_max" in ingredient:
            upper = ingredient["quantity_max"]
            require(
                number(qty) and number(upper) and upper >= qty,
                f"{name} has an invalid range",
            )
        for key in ("estimated", "optional"):
            require(
                key not in ingredient or type(ingredient[key]) is bool,
                f"{name} has invalid {key}",
            )
        options = ingredient.get("alternatives", [])
        require(
            isinstance(options, list) and all(map(text, options)),
            f"{name} has invalid alternatives",
        )

    require(isinstance(r["steps"], list) and r["steps"], "Missing steps")
    for i, step in enumerate(r["steps"], 1):
        require(
            text(step["title"]) and text(step["instruction"]), f"Incomplete step {i}"
        )
        if "duration_minutes" in step:
            require(number(step["duration_minutes"]), f"Invalid duration at step {i}")
    for entry in [r, *r["steps"]]:
        path = Path(entry["image"])
        require(
            not path.is_absolute()
            and path.suffix == ".jpg"
            and (directory / path).resolve().is_relative_to(directory)
            and (directory / path).is_file(),
            f"Invalid or missing image {path}",
        )
        stamp = entry.get("cover_timestamp" if entry is r else "video_timestamp")
        if stamp is not None:
            require(
                number(stamp) and stamp < duration,
                f"{path} timestamp {stamp} outside {duration:g}s clip",
            )


def minutes(value):
    if value is None:
        return "Varies"
    if value and value % 60 == 0:
        return f"{value // 60:g} hr"
    return f"{value:g} min"


def clock(seconds):
    minutes, remainder = divmod(seconds, 60)
    return f"{int(minutes)}:{remainder:05.2f}".rstrip("0").rstrip(".")


def amount(value):
    whole, fraction = divmod(value, 1)
    glyph = {0.25: "¼", 0.5: "½", 0.75: "¾"}.get(fraction)
    if glyph:
        return (str(int(whole)) if whole else "") + glyph
    return f"{value:g}"


def ingredient_line(ingredient, estimated):
    name = ingredient["item"]
    if ingredient.get("variety"):
        name += f" ({ingredient['variety']})"
    parts = [" or ".join([name, *ingredient.get("alternatives", [])])]
    qty = ingredient["quantity"]
    if qty is not None:
        measure = amount(qty)
        if "quantity_max" in ingredient:
            measure += "–" + amount(ingredient["quantity_max"])
        unit = ingredient["unit"]
        if unit:
            abbreviations = ("g", "kg", "ml", "l", "tsp", "tbsp", "lb", "oz")
            if ingredient.get("quantity_max", qty) > 1 and unit not in abbreviations:
                unit += "es" if unit.endswith(("ch", "sh", "s")) else "s"
            measure += " " + unit
        if ingredient.get("estimated", estimated):
            measure = "about " + measure
        parts.append(measure)
    for key in ("preparation", "notes"):
        if ingredient.get(key):
            parts.append(ingredient[key])
    if ingredient.get("optional"):
        parts.append("optional")
    line = " · ".join(parts)
    if ingredient.get("group"):
        line += f" ({ingredient['group']})"
    return line


def attribution(r):
    author = r["source"]["author"]
    credit = (
        f"Adapted from the video by {author}."
        if author
        else "Adapted from the recorded demonstration."
    )
    flags = r["estimated"]
    if flags["time"] and flags["servings"]:
        return credit + " Timing and yield are estimates."
    if flags["time"]:
        return credit + " Timing is estimated."
    if flags["servings"]:
        return credit + " Yield is estimated."
    return credit


def recording(
    filename,
    durations,
    *,
    title,
    tags=(),
    subject="",
    path=None,
    note="",
):
    return dict(
        video=filename,
        title=title,
        # Treat "chicken thighs" and "chicken-thighs" as one filter.
        tags=[tag.lower().replace(" ", "-") for tag in tags],
        label=" · ".join(tags) or subject,
        path=path,
        href="raw_videos/" + quote(filename),
        length=clock(round(durations[filename])),
        note=note,
        search=" ".join(filter(None, [title, *tags, subject, note, filename])),
    )


def render_recipe(env, r, directory, video):
    def embed(filename):
        data = (directory / filename).read_bytes()
        return "data:image/jpeg;base64," + base64.b64encode(data).decode("ascii")

    title = r["title"]
    timestamps = [
        r.get("cover_timestamp"),
        *(s.get("video_timestamp") for s in r["steps"]),
    ]
    timings = r["time"]
    links = r.get("references", {}).copy()
    if r["source"]["url"]:
        links["Source"] = r["source"]["url"]
    ingredients = [
        ingredient_line(i, r["estimated"]["quantities"]) for i in r["ingredients"]
    ]
    cook = (
        minutes(timings["cook_minutes"])
        if timings["cook_minutes"] is not None
        else r.get("cook_label", "Varies")
    )
    context = dict(
        r=r,
        video=video,
        links=links,
        full_title=title + (f" ({r['native_title']})" if r["native_title"] else ""),
        prep=minutes(timings["prep_minutes"]),
        cook=cook,
        yield_name="Serves" if r["servings"] else "Makes",
        yield_value=r["servings"] or r.get("yield_label", "1 batch"),
        ingredients=ingredients,
        attribution=attribution(r),
        paragraphs=[
            " ".join(p.splitlines()) for p in r["detailed_description"].split("\n\n")
        ],
        cover_alt=r.get("image_alt", title),
        root="" if directory == ROOT else "../../",
        timestamps=[clock(s) for s in timestamps] if None not in timestamps else [],
        embed=embed,
    )
    outputs = {}
    for suffix in ("html", "md"):
        template = env.get_template(f"recipe.{suffix}.j2")
        outputs[directory / f"recipe.{suffix}"] = (
            template.render(context).rstrip() + "\n"
        )
    search = " ".join(
        filter(
            None,
            [
                r["native_title"],
                r["romanized_title"],
                r["description"],
                r["cuisine"],
                r["source"]["author"],
                *ingredients,
            ],
        )
    )
    video["search"] += " " + search
    video["cook"] = cook
    video["image"] = r["image"]
    return outputs


def generate():
    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        undefined=StrictUndefined,
        autoescape=select_autoescape(["html.j2"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    collection = yaml.safe_load((ROOT / "collection.yaml").read_text())
    durations = {
        p.name: video_seconds(p)
        for p in sorted((ROOT / "raw_videos").iterdir())
        if p.suffix.lower() in {".mp4", ".mov"}
    }
    outputs = {}
    cards = {}
    videos = []
    for path in [ROOT / "recipe.yaml", *sorted(ROOT.glob("cookbook/*/recipe.yaml"))]:
        try:
            r = yaml.safe_load(path.read_text())
            folder = path.parent
            key = r["id"]
            require(key not in cards, f"Duplicate ID {key}")
            require(re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", key), f"Invalid ID {key}")
            expected = "tomato-beef-soup" if folder == ROOT else folder.name
            require(key == expected, f"Expected ID {expected}")
            video = r["source"]["video"]
            require(video in durations, f"Missing source recording {video}")
            validate_recipe(r, folder, durations[video])
            record = recording(
                video,
                durations,
                title=r["title"],
                tags=r["tags"],
                path="" if folder == ROOT else f"cookbook/{key}/",
                note=r["source"].get("note", ""),
            )
            outputs.update(render_recipe(env, r, folder, record))
            cards[key] = record
            videos.append(record)
        except (KeyError, TypeError, ValueError, yaml.YAMLError) as error:
            raise ValueError(f"{path.relative_to(ROOT)}: {error}") from error

    for other in collection["other"]:
        videos.append(
            recording(
                other["video"],
                durations,
                title=other["title"],
                subject=other["category"],
            )
        )
    filenames = {v["video"] for v in videos}
    require(len(filenames) == len(videos), "A recording was listed more than once")
    require(
        filenames == durations.keys(),
        f"Uncataloged recordings: {sorted(durations.keys() - filenames)}",
    )
    videos.sort(key=lambda v: v["video"])
    featured = collection["featured"]
    require(
        len(set(featured)) == len(featured) and set(featured) <= cards.keys(),
        "Invalid featured recipe IDs",
    )
    recipes = [cards[k] for k in featured]
    recipes.extend(
        sorted(
            (cards[k] for k in cards.keys() - set(featured)),
            key=lambda c: c["title"].casefold(),
        )
    )
    tags = sorted({tag for recipe in recipes for tag in recipe["tags"]})
    for filename in ("index.html", "catalog.md"):
        template = env.get_template(filename + ".j2")
        outputs[ROOT / filename] = (
            template.render(
                recipes=recipes,
                videos=videos,
                tags=tags,
            ).rstrip()
            + "\n"
        )
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate sources and report stale outputs without writing",
    )
    args = parser.parse_args()
    try:
        outputs = generate()
    except (
        ValueError,
        OSError,
        KeyError,
        yaml.YAMLError,
        subprocess.CalledProcessError,
    ) as error:
        raise SystemExit(str(error)) from error
    changed = [
        p for p, body in outputs.items() if not p.exists() or p.read_text() != body
    ]
    if args.check and changed:
        raise SystemExit(
            "Run python3 generate.py to update:\n"
            + "\n".join(str(p.relative_to(ROOT)) for p in changed)
        )
    for path in changed:
        path.write_text(outputs[path])
    print(f"Validated {len(outputs)} outputs. Updated {len(changed)} files.")


if __name__ == "__main__":
    main()
