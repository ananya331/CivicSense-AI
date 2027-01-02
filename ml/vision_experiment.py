"""Local CPU experiment. Only invoke after owner approval for this exact label digest."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from ml.acquire import storage
from ml.artifact import verified_bytes
from ml.evaluation import evaluate
from ml.preflight import check_inputs, missing_packages
from ml.readiness import inspect_reviews
from ml.road_source import folder

MODELS = ("majority", "cnn", "mobilenet")


def authorize(report, approved_digest):
    if (
        report["blockers"]
        or not approved_digest
        or approved_digest != report["labels_sha256"]
    ):
        raise ValueError(
            "Blocked: review incomplete or approval does not match snapshot"
        )


def build(kind, torch):
    nn = torch.nn
    if kind == "cnn":
        layers = []
        channels = 3
        for width in (16, 32, 64):
            layers.extend(
                [nn.Conv2d(channels, width, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2)]
            )
            channels = width
        return nn.Sequential(
            *layers, nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(64, 1)
        )
    if kind != "mobilenet":
        raise ValueError("Unknown architecture")
    # Never download weights implicitly. Use separately approved local safetensors.
    from safetensors.torch import load
    from torchvision.models import mobilenet_v3_small

    model = mobilenet_v3_small(weights=None)
    return model, load


def save_candidate(report, artifact=None):
    """Private validation-only bundle. A directory is incomplete without its report."""
    parent = storage() / "experiments" / "candidates"
    if parent.resolve() != parent:
        raise ValueError("Redirected experiment folder")
    target = parent / uuid4().hex
    target.mkdir(parents=True, exist_ok=False)
    metadata = dict(report, stage="validation-only", deployment_approved=False)
    if artifact is not None:
        file = target / "model.safetensors"
        file.write_bytes(artifact)
        metadata["artifact_sha256"] = sha256(artifact).hexdigest()
        verified_bytes(file, metadata["artifact_sha256"])
    temp = target / "report.tmp"
    temp.write_text(json.dumps(metadata, allow_nan=False, indent=2), encoding="utf8")
    temp.replace(target / "report.json")
    return target.name


def run(kind, approved_digest, weights=None, weights_sha=None, *, export=False):
    if kind not in MODELS:
        raise ValueError("Unknown model")
    rows, labels, report = inspect_reviews()
    authorize(report, approved_digest)
    if missing_packages(kind):
        raise ValueError("Check training pins with python -m ml.preflight")
    check_inputs(rows, folder())
    keys = {
        split: sorted(k for k in labels if rows[k][0] == split)
        for split in ("train", "validation")
    }
    truth = [labels[k] for k in keys["validation"]]
    result = dict(
        snapshot=report["version"],
        labels_sha256=approved_digest,
        model=kind,
        seed=42,
        support=report["support"],
    )
    if kind == "majority":
        prediction = int(2 * sum(labels[k] for k in keys["train"]) > len(keys["train"]))
        result.update(
            validation=evaluate(truth, [prediction] * len(truth)), constant=prediction
        )
        if export:
            result["candidate_id"] = save_candidate(result)
        return result

    import torch
    from torchvision import transforms as T

    from ml.review import photograph

    torch.manual_seed(42)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    model = build(kind, torch)
    if kind == "mobilenet":
        if not weights or not weights_sha:
            raise ValueError("Supply reviewed weights and independent digest")
        model, load = model
        model.load_state_dict(
            load(verified_bytes(Path(weights), weights_sha)), strict=True
        )
        model.requires_grad_(False)
        model.classifier = torch.nn.Linear(576, 1)
        result["weights_sha256"] = weights_sha
    train = T.Compose(
        [T.Resize((224, 224)), T.RandomHorizontalFlip(), T.ColorJitter(0.1, 0.1)]
    )
    resize = T.Resize((224, 224))
    tensor = T.Compose(
        [T.ToTensor(), T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])]
    )

    def batches(split):
        ids = keys[split]
        augment = split == "train"
        order = torch.randperm(len(ids)).tolist() if augment else list(range(len(ids)))
        for start in range(0, len(ids), 8):
            batch = [ids[i] for i in order[start : start + 8]]
            images = []
            for key in batch:
                image = photograph(dict(id=key, split=split, jpg=rows[key][1]))
                images.append(tensor((train if augment else resize)(image)))
            yield (
                torch.stack(images),
                torch.tensor([labels[k] for k in batch], dtype=torch.float32),
            )

    optimizer = torch.optim.Adam(
        (p for p in model.parameters() if p.requires_grad), lr=0.001
    )
    loss = torch.nn.BCEWithLogitsLoss()
    for _ in range(3):
        model.train()
        if kind == "mobilenet":
            model.features.eval()
        for x, y in batches("train"):
            optimizer.zero_grad()
            loss(model(x).flatten(), y).backward()
            optimizer.step()
    model.eval()
    scores = []
    with torch.inference_mode():
        for x, _ in batches("validation"):
            scores.extend(model(x).flatten().sigmoid().tolist())
    result.update(
        epochs=3,
        batch_size=8,
        torch=str(torch.__version__),
        validation=evaluate(truth, scores),
        preprocessing=dict(
            size=[224, 224], mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]
        ),
        optimizer="Adam",
        learning_rate=0.001,
    )
    if export:
        from safetensors.torch import save

        result["candidate_id"] = save_candidate(result, save(model.state_dict()))
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("kind", choices=MODELS)
    cli.add_argument("--approved-digest", required=True)
    cli.add_argument("--weights")
    cli.add_argument("--weights-sha")
    cli.add_argument(
        "--export", action="store_true", help="Write a local validation candidate only"
    )
    cli.add_argument(
        "--track", action="store_true", help="Use a private local MLflow database"
    )
    args = vars(cli.parse_args())
    tracking = args.pop("track")
    report = run(**args)
    if tracking:
        from ml.tracking import track

        report["run_id"] = track(report)
    print(json.dumps(report, indent=2, allow_nan=False))
