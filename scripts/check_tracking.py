"""Disposable tracking integration with synthetic data only. Run as a module."""

import os
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from ml.artifact import verified_bytes
from ml.evaluation import evaluate
from ml.tracking import track


def exercise(root):
    os.environ["MLFLOW_DISABLE_TELEMETRY"] = "true"
    import numpy as np
    from mlflow import MlflowClient
    from safetensors.numpy import load, save

    data = save({"fixture": np.zeros(1, dtype=np.float32)})
    file = root / "fixture.safetensors"
    file.write_bytes(data)
    digest = sha256(data).hexdigest()
    assert load(verified_bytes(file, digest))["fixture"].item() == 0
    (root / "CivicSense-AI" / "data").mkdir(parents=True)
    report = dict(
        snapshot="synthetic",
        model="fixture",
        seed=42,
        labels_sha256=digest,
        validation=evaluate([0, 1], [0.2, 0.6]),
    )
    key = track(report)
    db = root / "CivicSense-AI" / "data" / "experiments" / "runs.db"
    client = MlflowClient(tracking_uri="sqlite:///" + db.as_posix())
    run = client.get_run(key)
    assert run.info.status == "FINISHED"
    assert run.data.params["snapshot"] == "synthetic"
    assert run.data.metrics["tp"] == 1 and run.data.metrics["tn"] == 1
    assert not client.list_artifacts(key)
    print("Synthetic only: safe tensor round trip and local tracking readback passed")


def main():

    base = Path(os.environ["LOCALAPPDATA"]) / "CivicSense-AI" / "test-temp"
    if base.resolve() != base or any(
        p.lower().startswith("onedrive") for p in base.parts
    ):
        raise ValueError("Expected private local scratch")
    base.mkdir(parents=True, exist_ok=True)
    # Process exit releases all pooled SQLite handles before Windows cleanup.
    with TemporaryDirectory(dir=base) as tmp:
        subprocess.run(
            [
                sys.executable,
                "-c",
                "from scripts.check_tracking import exercise, Path, os; exercise(Path(os.environ['LOCALAPPDATA']))",
            ],
            env=dict(os.environ, LOCALAPPDATA=tmp),
            check=True,
        )


if __name__ == "__main__":
    main()
