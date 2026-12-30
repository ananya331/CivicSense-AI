import pytest

from backend.config import get_environment


def test_default_is_development(monkeypatch):
    monkeypatch.delenv("CIVICSENSE_ENV", raising=False)
    assert get_environment() == "development"


@pytest.mark.parametrize("name", ["development", "test"])
def test_supported_environments(monkeypatch, name):
    monkeypatch.setenv("CIVICSENSE_ENV", name)
    assert get_environment() == name


@pytest.mark.parametrize("name", ["", "production", "typo"])
def test_invalid_environment_fails_without_echoing_input(monkeypatch, name):
    monkeypatch.setenv("CIVICSENSE_ENV", name)
    with pytest.raises(ValueError) as error:
        get_environment()
    assert str(error.value) == "CIVICSENSE_ENV must be development or test"
