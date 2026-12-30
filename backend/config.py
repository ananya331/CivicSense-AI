"""Read local settings without loading secrets or starting services."""

import os


def get_environment() -> str:
    """Only local development and automated testing are configured in M1."""
    environment = os.getenv("CIVICSENSE_ENV", "development")
    if environment not in {"development", "test"}:
        raise ValueError("CIVICSENSE_ENV must be development or test")
    return environment
