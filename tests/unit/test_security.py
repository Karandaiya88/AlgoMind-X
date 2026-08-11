"""
Unit tests for app/core/security.py — pure function tests, no DB needed.

The auth router endpoints themselves (signup/login/me) were verified
manually end-to-end against a real local Postgres instance during
development (see commit notes) — that's where the passlib/bcrypt version
incompatibility bug was actually caught. These tests cover the underlying
hashing/token logic in isolation so regressions are caught automatically.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "apps" / "api"))

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


class TestPasswordHashing:
    def test_hash_is_not_the_plaintext(self):
        hashed = hash_password("mysecretpassword")
        assert hashed != "mysecretpassword"

    def test_correct_password_verifies(self):
        hashed = hash_password("mysecretpassword")
        assert verify_password("mysecretpassword", hashed) is True

    def test_incorrect_password_fails(self):
        hashed = hash_password("mysecretpassword")
        assert verify_password("wrongpassword", hashed) is False

    def test_same_password_produces_different_hashes(self):
        # bcrypt salts each hash independently — this is expected and
        # important (prevents rainbow-table attacks across users).
        hash1 = hash_password("samepassword")
        hash2 = hash_password("samepassword")
        assert hash1 != hash2
        assert verify_password("samepassword", hash1) is True
        assert verify_password("samepassword", hash2) is True

    def test_long_password_does_not_crash(self):
        # Regression test for the passlib/bcrypt 72-byte incompatibility
        # bug found during manual testing — hash_password truncates
        # safely instead of raising.
        long_password = "a" * 200
        hashed = hash_password(long_password)
        assert verify_password(long_password, hashed) is True


class TestJWT:
    def test_create_and_decode_round_trip(self):
        token = create_access_token(subject="user-123")
        decoded_subject = decode_access_token(token)
        assert decoded_subject == "user-123"

    def test_invalid_token_returns_none(self):
        assert decode_access_token("not.a.valid.token") is None

    def test_tampered_token_returns_none(self):
        token = create_access_token(subject="user-123")
        tampered = token[:-5] + "aaaaa"
        assert decode_access_token(tampered) is None

    def test_empty_token_returns_none(self):
        assert decode_access_token("") is None
