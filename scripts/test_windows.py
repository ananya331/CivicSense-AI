"""Run the whole suite with isolated, user-local Windows scratch space."""

import os
import subprocess
import sys
from pathlib import Path
from uuid import uuid4


def main():
    root = Path(__file__).resolve().parents[1]
    base = (Path(os.environ["LOCALAPPDATA"]) / "CivicSense-AI" / "test-temp").resolve()
    forbidden = [
        root,
        *(
            Path(v).resolve()
            for k, v in os.environ.items()
            if k.lower().startswith("onedrive") and v
        ),
    ]
    if any(base.is_relative_to(p) for p in forbidden) or any(
        part.lower().startswith("onedrive") for part in base.parts
    ):
        raise ValueError("Test scratch space must be outside OneDrive and checkout")
    base.mkdir(parents=True, exist_ok=True)
    scratch = base / f"run-{uuid4().hex}"
    try:
        scratch.mkdir()
    except PermissionError as error:
        raise SystemExit(
            f"Cannot create a test directory under {base}. Check user write access."
        ) from error
    else:
        env = dict(
            os.environ,
            TEMP=str(scratch),
            TMP=str(scratch),
            TMPDIR=str(scratch),
            MPLCONFIGDIR=str(Path(scratch) / "mpl"),
        )
        # Pytest can clear basetemp. Only pass an unused child of this unique run.
        return subprocess.call(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "--basetemp",
                str(Path(scratch) / "pytest"),
                "-p",
                "no:cacheprovider",
            ],
            cwd=root,
            env=env,
        )


if __name__ == "__main__":
    sys.exit(main())
