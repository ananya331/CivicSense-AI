"""Acquire one bounded, privacy-minimized NYC 311 snapshot using Python 3.12."""

import csv
import hashlib
import json
import os
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

API = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
START = "2024-06-01T00:00:00"
END = "2024-06-15T00:00:00"
CATEGORIES = ("Street Condition", "Sewer", "Water System")
FIELDS = ("created_date", "closed_date", "complaint_type", "status", "borough")
SELECT = ("unique_key", *FIELDS, "latitude", "longitude")
LIMIT = 10000
MAX_BYTES = 8_000_000
WHERE = (
    f"created_date >= '{START}' AND created_date < '{END}' "
    f"AND complaint_type in {CATEGORIES}"
)


def query(select, **options):
    params = {"$select": select, "$where": WHERE, **options}
    return API + "?" + urlencode(params)


URL = query(",".join(SELECT), **{"$order": "created_date,unique_key", "$limit": LIMIT})


def fetch(url):
    with urlopen(url, timeout=60) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("API response exceeds size limit")
    return json.loads(data)


def validate(records, expected):
    if not 0 < expected <= LIMIT or len(records) != expected:
        raise ValueError("Empty, truncated or oversized sample")
    seen = set()
    rows = []
    negative = 0
    for item in records:
        key = item["unique_key"]
        if not key or key in seen:
            raise ValueError("Missing or duplicate request key")
        seen.add(key)
        if item["complaint_type"] not in CATEGORIES:
            raise ValueError("Unexpected category")
        created = datetime.fromisoformat(item["created_date"])
        if not datetime.fromisoformat(START) <= created < datetime.fromisoformat(END):
            raise ValueError("Outside sampling window")
        if item.get("closed_date"):
            negative += datetime.fromisoformat(item["closed_date"]) < created
        row = {field: item.get(field) or "" for field in FIELDS}
        row["lat_grid"] = row["lon_grid"] = ""
        if item.get("latitude") and item.get("longitude"):
            lat, lon = float(item["latitude"]), float(item["longitude"])
            if not (40 <= lat <= 41 and -75 <= lon <= -73):
                raise ValueError("Coordinates outside broad NYC bounds")
            row.update(lat_grid=f"{lat:.2f}", lon_grid=f"{lon:.2f}")
        rows.append(row)
    stats = {
        "records": len(rows),
        "categories": Counter(row["complaint_type"] for row in rows),
        "statuses": Counter(row["status"] for row in rows),
        "boroughs": Counter(row["borough"] for row in rows),
        "missing": {k: sum(not row[k] for row in rows) for k in rows[0]},
        "negative_durations": negative,
    }
    return rows, stats


def storage():
    root = (Path(os.environ["LOCALAPPDATA"]) / "CivicSense-AI" / "data").resolve()
    sync = [
        Path(v).resolve()
        for k, v in os.environ.items()
        if k.lower().startswith("onedrive") and v
    ]
    if any(part.lower().startswith("onedrive") for part in root.parts) or any(
        root.is_relative_to(path) for path in sync
    ):
        raise ValueError("Refusing storage under OneDrive")
    return root


def acquire():
    root = storage()
    expected = int(fetch(query("count(*) AS total"))[0]["total"])
    if not 0 < expected <= LIMIT:
        raise ValueError("Sample count outside allowed range")
    rows, stats = validate(fetch(URL), expected)
    now = datetime.now(UTC)
    folder = root / "raw" / now.strftime("%Y%m%dT%H%M%S%fZ")
    if (root / "raw").resolve().parent != root:
        raise ValueError("Unexpected raw directory target")
    folder.mkdir(parents=True)
    path = folder / "requests.csv"
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    manifest = {
        "url": URL,
        "retrieved_utc": now.isoformat(),
        "schema": 1,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "bytes": path.stat().st_size,
        **stats,
    }
    (folder / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return folder, manifest


if __name__ == "__main__":
    directory, report = acquire()
    print(directory)
    print(json.dumps(report, indent=2))
