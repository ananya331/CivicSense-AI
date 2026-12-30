"""Validate and retain a versioned historical Kolkata boundary reference."""

import hashlib
import json
from datetime import UTC, datetime
from urllib.request import urlopen

from ml.acquire import storage

REVISION = "cd528915e5f69c54b6d3ca858feb5ae56e3e7b3b"
URL = (
    "https://raw.githubusercontent.com/datameet/Municipal_Spatial_Data/"
    f"{REVISION}/Kolkata/kolkata.geojson"
)
DIGEST = "397a9317bfd23f0e38056eb03428bd22713e24c21b966871122df5d0b24cdcbc"
LIMIT = 3_000_000
CREDIT = "DataMeet Trust, Pune chapter (Kolkata municipal spatial data)"
LICENSE = "https://creativecommons.org/licenses/by-sa/2.5/in/"


def inspect_map(document):
    if document["type"] != "FeatureCollection" or not document["crs"]["properties"][
        "name"
    ].endswith(":CRS84"):
        raise ValueError("Unexpected layer or coordinate reference system")
    wards = set()
    points = 0
    for feature in document["features"]:
        ward = int(feature["properties"]["WARD"])
        if ward <= 0 or ward in wards:
            raise ValueError("Invalid or duplicate ward number")
        wards.add(ward)
        geometry = feature["geometry"]
        if geometry["type"] != "MultiPolygon" or not geometry["coordinates"]:
            raise ValueError("Expected ward multipolygons")
        for polygon in geometry["coordinates"]:
            if not polygon:
                raise ValueError("Empty polygon")
            for ring in polygon:
                if len(ring) < 4 or ring[0] != ring[-1]:
                    raise ValueError("Invalid ring")
                for lon, lat in ring:
                    if not (88 < lon < 89 and 22 < lat < 23):
                        raise ValueError("Point outside broad Kolkata bounds")
                    points += 1
    if not wards:
        raise ValueError("Empty layer")
    return {
        "wards": len(wards),
        "coordinate_pairs": points,
        "absent_from_1_to_144": sorted(set(range(1, 145)) - wards),
    }


def acquire():
    root = storage()
    parent = root / "india" / "kolkata" / "raw"
    if parent.resolve() != parent:
        raise ValueError("Redirected data directory")
    with urlopen(URL, timeout=45) as response:
        raw = response.read(LIMIT + 1)
    if len(raw) > LIMIT or hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected file size or checksum")
    stats = inspect_map(json.loads(raw))
    now = datetime.now(UTC)
    manifest = {
        "url": URL,
        "sha256": DIGEST,
        "bytes": len(raw),
        "retrieved_utc": now.isoformat(),
        "attribution": CREDIT,
        "license": LICENSE,
        "scope": "Historical map only. No routing.",
        **stats,
    }
    folder = parent / now.strftime("%Y%m%dT%H%M%S%fZ")
    folder.mkdir(parents=True)
    (folder / "kolkata.geojson").write_bytes(raw)
    (folder / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return folder, manifest


if __name__ == "__main__":
    directory, report = acquire()
    print(directory, json.dumps(report, indent=2))
