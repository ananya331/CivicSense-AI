"""Selective immutable RDD2022 India v1 acquisition. Never request the full ZIP."""

import hashlib
import io
import json
import re
import struct
import zipfile
import zlib
from pathlib import Path
from urllib.request import Request, urlopen

from ml.acquire import storage

URL = "https://ndownloader.figshare.com/files/38030910"
TOTAL = 13264172619
BASE = 609341079  # byte zero of the stored (uncompressed) nested India.zip
SIZE = 526709145
TAIL = 2000000
INDEX = "f9b671c769798118fd17593b56ebc35052ac19524a614ec6e8f931488dfdf190"
XML = "a7bcd84f0f509ed1e90c3411c0754b0f7e95ef78d1dfc484baa4a99a0b5a5890"
STARTS = (0, 1500, 3000, 4500, 6000, 7500)
SOURCE_HASH = "283fcd52b58afb0c3f7395fb7f55ac9a13485261bdaa67530fdebd2e392c365c"
BLOCK_HASHES = (
    "b0afae854c7233da8fad1eef2e4610287241caa04f1d1dc8bf282d4c2000d90e",
    "486f0e36f9ae429d8710932a5c7d13cd906cd85083126a92cfdd742c003da310",
    "3ae3a098fcd81cbe843bc1c07ff39a3920ac13e8c2a87142907ea6e3501d5460",
    "5d39db1322fd019b37af750e09615e8c56370725a31f3f0493f1003fc6098910",
    "64971032a22afbdc467c1fd80c6ce9d0646f21875f89c94b69eebb2244da618c",
    "4df6fd677804aed6198c773ad8485d0cc40db94650490f44c1a2978295457e8a",
)
CAP = 60_000_000
VERSION = "rdd2022-v1-india-600"
CREDIT = "Arya et al., RDD2022 v1, https://doi.org/10.6084/m9.figshare.21431547.v1"
TERMS = "DOI CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ ; observe image CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ . Private analysis only here."


def folder():
    root = storage()
    dest = root / "india" / "vision" / VERSION
    if dest.resolve() != dest or dest.is_relative_to(
        Path(__file__).resolve().parents[1]
    ):
        raise ValueError("Refusing redirected or workspace storage")
    return dest


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fetch(start, end, digest=None):
    if not 0 <= start < end <= SIZE or end - start > 8_000_000:
        raise ValueError("Range outside budget")
    span = f"{BASE + start}-{BASE + end - 1}"
    request = Request(
        URL, headers={"Range": f"bytes={span}", "Accept-Encoding": "identity"}
    )
    with urlopen(request, timeout=90) as response:
        if (
            response.status != 206
            or response.headers.get("Content-Range") != f"bytes {span}/{TOTAL}"
        ):
            raise ValueError("Server did not honor range. Full download refused.")
        data = response.read(end - start + 1)
    if len(data) != end - start or (digest and sha(data) != digest):
        raise ValueError("Truncated or changed byte range")
    return data


def position(entry):
    # zipfile offsets are relative to the in-memory tail, not India.zip.
    return entry.header_offset + SIZE - TAIL


def extract(block, offset, entry):
    """Read one small, plain deflate member. No archive path is used for output."""
    start = position(entry) - offset
    if start < 0 or entry.file_size > 2_000_000 or entry.compress_type != 8:
        raise ValueError("Unsafe entry")
    magic, _, flags, method, _, _, crc, packed, size, n, extra = struct.unpack_from(
        "<I5H3I2H", block, start
    )
    name = block[start + 30 : start + 30 + n].decode("ascii")
    if (
        flags & 9
        or magic != 0x04034B50
        or method != 8
        or name != entry.filename
        or not re.fullmatch(
            r"India/train/(images/India_\d{6}\.jpg|annotations/xmls/India_\d{6}\.xml)",
            name,
        )
        or (crc, packed, size) != (entry.CRC, entry.compress_size, entry.file_size)
    ):
        raise ValueError("Invalid local header")
    pos = start + 30 + n + extra
    decoder = zlib.decompressobj(-15)
    raw = decoder.decompress(block[pos : pos + packed], size + 1)
    if (
        len(raw) != size
        or not decoder.eof
        or decoder.unused_data
        or zlib.crc32(raw) != crc
    ):
        raise ValueError("Damaged ZIP member")
    return raw


def store(path, data):
    if path.exists():
        if path.is_symlink() or path.read_bytes() != data:
            raise ValueError("Refusing to overwrite changed original")
    else:
        with path.open("xb") as stream:
            stream.write(data)


def acquire():
    dest = folder()
    raw = dest / "raw"
    if raw.resolve() != raw:
        raise ValueError("Redirected raw folder")
    raw.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(fetch(SIZE - TAIL, SIZE, INDEX))) as archive:
        entries = archive.infolist()
    images = sorted(
        [
            x
            for x in entries
            if x.filename.startswith("India/train/images/")
            and x.filename.endswith(".jpg")
        ],
        key=position,
    )
    annotations = {
        Path(x.filename).stem: x for x in entries if x.filename.endswith(".xml")
    }
    tests = sum(
        x.filename.startswith("India/test/images/") and x.filename.endswith(".jpg")
        for x in entries
    )
    ids = {Path(x.filename).stem for x in images}
    if (len(images), len(ids), tests) != (7706, 7706, 1959) or ids != set(annotations):
        raise ValueError("Unexpected India inventory")
    start = 106686044
    xml = fetch(start, 108671847, XML)
    used = TAIL + len(xml)
    files = []
    blocks = []
    for i in STARTS:
        a, b = position(images[i]), position(images[i + 100])
        used += b - a
        if used > CAP:
            raise ValueError("Transfer cap reached")
        data = fetch(a, b, BLOCK_HASHES[len(blocks)])
        blocks.append(sha(data))
        for image in images[i : i + 100]:
            key = Path(image.filename).stem
            jpg = extract(data, a, image)
            label = extract(xml, start, annotations[key])
            store(raw / (key + ".jpg"), jpg)
            store(raw / (key + ".xml"), label)
            files.append(dict(id=key, block=i, jpg=sha(jpg), xml=sha(label)))
        print(i, len(files), used, flush=True)
    manifest = dict(
        version=VERSION,
        source=URL,
        attribution=CREDIT,
        terms=TERMS,
        india_train=len(images),
        official_test_excluded=tests,
        source_bytes=used,
        index_sha256=INDEX,
        xml_range_sha256=XML,
        block_hashes=blocks,
        files=files,
    )
    encoded = json.dumps(manifest, indent=2).encode()
    if sha(encoded) != SOURCE_HASH:
        raise ValueError("Unexpected subset manifest")
    store(dest / "source.json", encoded)


if __name__ == "__main__":
    acquire()
