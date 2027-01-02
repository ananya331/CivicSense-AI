"""Entirely synthetic control cases. No real predictions or trained weights."""

from hashlib import sha256

import pytest

from ml.artifact import verified_bytes
from ml.calibration import calibrate, decision, probability


def test_temperature():
    fit = {"a": [(1, 5), (0, 4), (0, -6)]}
    check = {"b": [(0, -2), (1, 2)]}
    assert calibrate(fit, check)["temperature"] > 1
    assert probability(-1000, 1) == 0
    assert probability(0, 3) == 0.5
    with pytest.raises(ValueError):
        calibrate(fit, fit)
    with pytest.raises(ValueError):
        calibrate(fit, {"b": [(0, -2)]})
    with pytest.raises(ValueError):
        probability(float("nan"), 1)


def test_uncertainty():
    assert decision(0.5, 0.2, 0.8) == "abstain"
    assert decision(0.9, 0.2, 0.8) == "pothole"
    assert decision(0.1, 0.2, 0.8) == "no_visible_pothole"
    with pytest.raises(ValueError):
        decision(1.1, 0.2, 0.8)


def test_artifact_bounds(tmp_path):
    file = tmp_path / "test.safetensors"
    data = b"synthetic bytes for integrity tests only"
    file.write_bytes(data)
    digest = sha256(data).hexdigest()
    assert verified_bytes(file, digest) == data
    with pytest.raises(ValueError):
        verified_bytes(file, digest, 5)
    with pytest.raises(ValueError):
        verified_bytes(file, "0" * 64)
    with pytest.raises(ValueError):
        verified_bytes(file.with_suffix(".pkl"), digest)
