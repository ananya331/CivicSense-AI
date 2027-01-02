"""Offline checks only. Never send passwords or email addresses to third parties."""

import os
from hashlib import sha256
from pathlib import Path
from time import time

import pyotp


def directory():
    return Path(os.environ["LOCALAPPDATA"]) / "CivicSense-AI"


def blocked(value):
    path = directory() / "blocked.sha256"
    if not path.exists():
        return False
    digest = sha256(value.strip().casefold().encode()).hexdigest()
    with path.open("r", encoding="ascii") as file:
        return any(line.strip() == digest for line in file)


def factor_path(key):
    return directory() / "authenticators" / (str(key) + ".key")


def validate_factor(key, otp):
    if not otp:
        return None
    code = otp.get_secret_value()
    if not code.isascii() or not code.isdigit() or len(code) != 6:
        return None
    try:
        secret = factor_path(key).read_text(encoding="ascii")
    except OSError:
        return None
    instant = int(time())
    if pyotp.TOTP(secret).verify(code, for_time=instant):
        return instant // 30
    return None
