"""Unit tests for app.core.security - password hashing and JWT lifecycle."""
import time

import pytest
from jose import JWTError

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_password_hash_and_verify_roundtrip():
    plain = "SuperSecret123!"
    hashed = hash_password(plain)
    assert hashed != plain
    assert verify_password(plain, hashed) is True


def test_password_verify_rejects_wrong_password():
    hashed = hash_password("correct-password")
    assert verify_password("wrong-password", hashed) is False


def test_access_token_roundtrip():
    token = create_access_token(subject="user-123")
    payload = decode_token(token)
    assert payload["sub"] == "user-123"
    assert payload["type"] == "access"


def test_refresh_token_has_refresh_type():
    token = create_refresh_token(subject="user-123")
    payload = decode_token(token)
    assert payload["type"] == "refresh"


def test_decode_token_rejects_tampered_token():
    token = create_access_token(subject="user-123")
    tampered = token[:-2] + "xx"
    with pytest.raises(JWTError):
        decode_token(tampered)
