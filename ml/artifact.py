"""Load only explicitly approved local state dictionaries. No pickle or URLs."""

from hashlib import sha256
from pathlib import Path


def verified_bytes(path, expected, limit=32 * 1024 * 1024):
    file = Path(path)
    if file.suffix != ".safetensors" or file.is_symlink() or not file.is_file():
        raise ValueError("Expected a local safetensors file")
    if not 0 < file.stat().st_size <= limit:
        raise ValueError("Invalid artifact size")
    with file.open("rb") as source:
        data = source.read(limit + 1)
    if len(data) > limit or sha256(data).hexdigest() != expected:
        raise ValueError("Artifact verification failed")
    return data
