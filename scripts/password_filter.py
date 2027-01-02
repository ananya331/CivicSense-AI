"""Build a local validation filter without sending user inputs or storing raw words."""

import gzip
import hashlib
import os
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/django/django/5.2.8/django/contrib/auth/common-passwords.txt.gz"
EXPECTED = "3c1baed62596de36860824eb3f436d5932d37ca8b06e59df78f5a44ec175afe4"


def main():
    with urllib.request.urlopen(URL, timeout=20) as response:
        data = response.read(200000)
    if hashlib.sha256(data).hexdigest() != EXPECTED:
        raise SystemExit("Validator checksum mismatch")
    root = Path(os.environ["LOCALAPPDATA"]) / "CivicSense-AI"
    root.mkdir(exist_ok=True, parents=True)
    path = root / "blocked.sha256"
    hashes = {
        hashlib.sha256(value.strip().casefold().encode()).hexdigest()
        for value in gzip.decompress(data).decode().splitlines()
    }
    if path.exists():
        hashes.update(path.read_text(encoding="ascii").splitlines())
    with path.with_suffix(".pending").open("x", encoding="ascii") as file:
        file.write("\n".join(sorted(hashes)) + "\n")
    path.with_suffix(".pending").replace(path)
    print(len(hashes), "local password denylist entries")


if __name__ == "__main__":
    main()
