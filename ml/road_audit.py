"""Offline inspection. No augmented, relabelled or resized originals are saved."""

import json
import re
from collections import Counter, defaultdict
from io import BytesIO
from itertools import combinations
from pathlib import Path

import numpy as np
from defusedxml import ElementTree
from PIL import Image

from ml.road_source import SOURCE_HASH, STARTS, VERSION, folder, sha

LABELS = ("D00", "D10", "D20", "D40")
# Preassigned by separated filename windows, before looking at outcomes.
SPLITS = ("train", "train", "validation", "train", "train", "test")
VIEWS = ("train", "validation", "test", "quarantine")


def boxes(xml, key, width, height):
    root = ElementTree.fromstring(xml, forbid_dtd=True)
    if (
        root.tag != "annotation"
        or root.findtext("filename") != key + ".jpg"
        or (int(root.findtext("size/width")), int(root.findtext("size/height")))
        != (width, height)
    ):
        raise ValueError("Image/XML mismatch")
    valid = []
    invalid = 0
    for obj in root.findall("object"):
        try:
            label = obj.findtext("name")
            x, y, u, v = [
                int(obj.findtext("bndbox/" + tag))
                for tag in ("xmin", "ymin", "xmax", "ymax")
            ]
            if not label or not (0 <= x < u <= width and 0 <= y < v <= height):
                raise ValueError("Invalid box")
            valid.append([label, x, y, u, v])
        except (ValueError, TypeError):
            invalid += 1
    return valid, invalid


def inspect(raw, item):
    key = item["id"]
    if not re.fullmatch(r"India_\d{6}", key):
        raise ValueError("Invalid filename")
    jpg = (raw / (key + ".jpg")).read_bytes()
    xml = (raw / (key + ".xml")).read_bytes()
    if sha(jpg) != item["jpg"] or sha(xml) != item["xml"]:
        raise ValueError("Checksum mismatch")
    with Image.open(BytesIO(jpg), formats=["JPEG"]) as image:
        w, h = image.size
        if w * h > 4_000_000:
            raise ValueError("Oversized JPEG")
        image.load()
        rgb = image.convert("RGB")
        small = np.asarray(rgb.convert("L").resize((9, 8), Image.Resampling.LANCZOS))
        dh = int.from_bytes(np.packbits(small[:, 1:] > small[:, :-1]).tobytes(), "big")
        valid, bad = boxes(xml, key, w, h)
        return dict(
            id=key,
            block=item["block"],
            format=image.format,
            mode=image.mode,
            width=w,
            height=h,
            exif=bool(image.getexif()),
            gps=34853 in image.getexif(),
            pixel_hash=sha(rgb.tobytes()),
            dhash=dh,
            boxes=valid,
            invalid_boxes=bad,
            dark_or_bright=bool(small.mean() < 40 or small.mean() > 215),
            low_contrast=bool(small.std() < 15),
        )


def partition(rows):
    parent = {r["id"]: r["id"] for r in rows}
    by_block = dict(zip(STARTS, SPLITS, strict=True))

    def find(b):
        while parent[b] != b:
            b = parent[b]
        return b

    exact = near = 0
    for a, b in combinations(rows, 2):
        same = a["pixel_hash"] == b["pixel_hash"]
        if same or (a["dhash"] ^ b["dhash"]).bit_count() <= 5:
            exact += int(same)
            near += int(not same)
            parent[find(b["id"])] = find(a["id"])
            for row in (a, b):
                row.setdefault("review", []).append((b if row is a else a)["id"])
    groups = defaultdict(list)
    for row in rows:
        groups[find(row["id"])].append(by_block[row["block"]])
    for row in rows:
        choices = groups[find(row["id"])]
        row["split"] = (
            choices[0]
            if len(set(choices)) == 1 and not row.get("invalid_boxes")
            else "quarantine"
        )
    if not set(SPLITS).issubset(r["split"] for r in rows):
        raise ValueError("Insufficient independent groups")
    return exact, near


def summarize(rows):
    counts = Counter()
    support = Counter()
    area = []
    for r in rows:
        labels = [box[0] for box in r["boxes"]]
        counts.update(labels)
        support.update(sorted(set(labels)))
        area.extend(
            100 * (u - x) * (v - y) / (r["width"] * r["height"])
            for label, x, y, u, v in r["boxes"]
        )
    return dict(
        images=len(rows),
        boxes=dict(sorted(counts.items())),
        image_support=dict(sorted(support.items())),
        empty=sum(not r["boxes"] and not r["invalid_boxes"] for r in rows),
        invalid_boxes=sum(r["invalid_boxes"] for r in rows),
        objects_per_image=Counter(len(r["boxes"]) for r in rows),
        multi_class=sum(len({box[0] for box in r["boxes"]}) > 1 for r in rows),
        area_percentiles=np.percentile(area, [10, 50, 90]).tolist() if area else [],
        box_area_bins=np.histogram(area, bins=[0, 1, 5, 10, 25, 100])[0].tolist(),
    )


def audit():
    root = folder()
    source = (root / "source.json").read_bytes()
    if sha(source) != SOURCE_HASH:
        raise ValueError("Source manifest changed")
    manifest = json.loads(source)
    files = manifest["files"]
    if (
        manifest["version"] != VERSION
        or len(files) != 600
        or len({i["id"] for i in files}) != 600
    ):
        raise ValueError("Unexpected subset")
    rows = []
    errors = {}
    for item in files:
        try:
            rows.append(inspect(root / "raw", item))
        except (
            OSError,
            ValueError,
            TypeError,
            ElementTree.ParseError,
            Image.DecompressionBombError,
        ) as exc:
            errors[item["id"]] = str(exc)
    if errors:
        raise ValueError(
            f"Quarantine before splitting: {len(errors)} missing/corrupt pairs. {list(errors.items())[:3]}"
        )
    exact, near = partition(rows)
    report = dict(
        version=VERSION,
        source_sha256=SOURCE_HASH,
        files_sha256_unique=len({i["jpg"] for i in files}),
        duplicate_boxes=sum(
            len(row["boxes"]) - len({tuple(b) for b in row["boxes"]}) for row in rows
        ),
        challenge_codes=list(LABELS),
        bytes_downloaded=manifest["source_bytes"],
        resolutions=Counter(f"{r['width']}x{r['height']}" for r in rows),
        formats=Counter(r["format"] for r in rows),
        modes=Counter(r["mode"] for r in rows),
        exact_pairs=exact,
        near_pairs=near,
        **{
            name: sum(r[name] for r in rows)
            for name in ["gps", "exif", "dark_or_bright", "low_contrast"]
        },
        corrupt_or_missing_pairs=len(errors),
        overall=summarize(rows),
        splits={
            split: summarize([r for r in rows if r["split"] == split])
            for split in VIEWS
        },
    )
    return rows, report


def export():
    rows, report = audit()
    root = folder()
    by_id = {r["id"]: r["split"] for r in rows}
    if any(
        by_id[other] != row["split"] for row in rows for other in row.get("review", [])
    ):
        raise ValueError("Similarity link crosses a split")
    report["split_sha256"] = {}
    for split in VIEWS:
        path = root / (split + ".json")
        if path.is_symlink():
            raise ValueError("Redirected split file")
        payload = json.dumps(
            [r for r in rows if r["split"] == split], indent=2
        ).encode()
        path.write_bytes(payload)
        report["split_sha256"][split] = sha(path.read_bytes())
    docs = Path(__file__).resolve().parents[1] / "docs" / "vision"
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "summary.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf8"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    export()
