"""Keep the web and analysis environments on the same reviewed image build."""

from pathlib import Path
from unittest import TestCase

import PIL


class ImageDependency(TestCase):
    def test_shared_image_version(self):
        root = Path(__file__).resolve().parents[1]
        for scope in ("analysis", "backend"):
            pins = (root / f"requirements-{scope}.txt").read_text().lower().splitlines()
            self.assertIn(f"pillow=={PIL.__version__}", pins)
        self.assertGreaterEqual(tuple(map(int, PIL.__version__.split("."))), (13, 1, 0))
