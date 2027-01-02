"""Optional, local-only experiment logging. No images, model objects or per-row scores."""

import os
import time

from ml.acquire import storage


def track(report):
    os.environ["MLFLOW_DISABLE_TELEMETRY"] = "true"
    from mlflow import MlflowClient

    home = storage() / "experiments"
    if home.resolve() != home:
        raise ValueError("Redirected tracking directory")
    home.mkdir(exist_ok=True)
    database = home / "runs.db"
    if database.resolve() != database:
        raise ValueError("Redirected tracker")
    client = MlflowClient(tracking_uri="sqlite:///" + database.as_posix())
    name = "india-road-validation"
    experiment = client.get_experiment_by_name(name)
    key = (
        experiment.experiment_id
        if experiment
        else client.create_experiment(name, artifact_location=home.as_uri())
    )
    run = client.create_run(key).info.run_id
    try:
        for field in (
            "snapshot",
            "labels_sha256",
            "seed",
            "model",
            "epochs",
            "batch_size",
            "torch",
            "weights_sha256",
        ):
            if field in report:
                client.log_param(run, field, report[field])
        now = int(time.time() * 1000)
        for field, value in report["validation"].items():
            if field == "confusion":
                for row, labels in zip(
                    value, (("tn", "fp"), ("fn", "tp")), strict=True
                ):
                    for label, n in zip(labels, row, strict=True):
                        client.log_metric(run, label, n, timestamp=now)
            elif value is not None:
                client.log_metric(run, field, value, timestamp=now)
    except Exception:
        client.set_terminated(run, status="FAILED")
        raise
    client.set_terminated(run)
    return run
