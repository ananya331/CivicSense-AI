"""Read-only training environment and development partition check. Never fits a model."""

import json
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from ml.readiness import inspect_reviews
from ml.review import checked
from ml.road_source import folder

PINS = Path(__file__).resolve().parents[1] / "requirements-training.txt"


def missing_packages(kind):
    needed = {
        "majority": set(),
        "cnn": {"torch", "torchvision", "safetensors"},
        "mobilenet": {"torch", "torchvision", "safetensors"},
        "text": {"scikit-learn", "scipy"},
    }[kind]
    pins = dict(
        line.split("==")
        for line in PINS.read_text().splitlines()
        if line and not line.startswith("#")
    )
    missing = []
    for name in sorted(needed):
        try:
            if version(name) == pins[name]:
                continue
        except PackageNotFoundError:
            pass
        missing.append(f"{name}=={pins[name]}")
    return missing


def check_inputs(rows, root):
    for key, (split, digest) in rows.items():
        if split not in {"train", "validation"} or Path(key).name != key:
            raise ValueError("Unexpected input")
        path = root / "raw" / (key + ".jpg")
        if path.resolve() != path:
            raise ValueError("Redirected input")
        checked(path, digest)
    return len(rows)


def inspect():
    rows, _, report = inspect_reviews()
    return {
        "verified_development_images": check_inputs(rows, folder()),
        "support": report["support"],
        "data_blockers": report["blockers"],
        "missing_or_mismatched": {
            name: missing_packages(name) for name in ("cnn", "mobilenet", "text")
        },
        "python_312": sys.version_info[:2] == (3, 12),
        "requires_explicit_training_authorization": True,
        "requires_independent_mobile_weights_review": True,
        "text_requires_separate_corpus_review": True,
    }


if __name__ == "__main__":
    print(json.dumps(inspect(), indent=2))
