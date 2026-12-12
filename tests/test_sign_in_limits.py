"""Limits on failed web sign-ins (ADR 0014): counts, windows, 429 with Retry-After, no member oracle."""

from __future__ import annotations

import os
import tempfile
import unittest
from unittest import mock

from fastapi.testclient import TestClient

from finsync.api import create_app
from finsync.core import SessionService
from finsync.core import sessions as sessions_module
from finsync.core.sign_in_limits import (
    MAX_PER_ADDRESS,
    MAX_PER_LOGIN,
    MAX_PER_LOGIN_AND_ADDRESS,
    WINDOW_SECONDS,
    SignInLimiter,
    TooManySignInAttempts,
)
from finsync.storage import FinSyncStorage

PASSWORD_A = "anna-jelszava-1"
_cheap_scrypt = mock.patch.multiple(sessions_module, _SCRYPT_N=2**10, _SCRYPT_P=1)


def setUpModule() -> None:
    _cheap_scrypt.start()


def tearDownModule() -> None:
    _cheap_scrypt.stop()


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


class SignInLimiterTest(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = Clock()
        self.limiter = SignInLimiter(clock=self.clock)

    def _fail(self, times: int, login: str = "anna", address: str = "198.51.100.1") -> None:
        for _ in range(times):
            self.limiter.check(login, address)
            self.limiter.failed(login, address)

    def test_the_login_and_address_limit_refuses_the_next_attempt(self) -> None:
        self._fail(MAX_PER_LOGIN_AND_ADDRESS)
        with self.assertRaises(TooManySignInAttempts) as refused:
            self.limiter.check("anna", "198.51.100.1")
        self.assertEqual(refused.exception.retry_after, WINDOW_SECONDS)
        # Another address, and another login from the same address, may still try.
        self.limiter.check("anna", "198.51.100.2")
        self.limiter.check("balint", "198.51.100.1")

    def test_the_window_slides(self) -> None:
        self._fail(1)
        self.clock.now += 600
        self._fail(MAX_PER_LOGIN_AND_ADDRESS - 1)
        with self.assertRaises(TooManySignInAttempts) as refused:
            self.limiter.check("anna", "198.51.100.1")
        # Free once the first failure is 15 minutes old.
        self.assertEqual(refused.exception.retry_after, WINDOW_SECONDS - 600)
        self.clock.now += WINDOW_SECONDS - 600
        self.limiter.check("anna", "198.51.100.1")

    def test_e_mail_logins_are_counted_in_any_case(self) -> None:
        for spelling in ("Anna@Example.test", "anna@example.test ", "ANNA@EXAMPLE.TEST"):
            self.limiter.failed(spelling, "198.51.100.1")
        self._fail(MAX_PER_LOGIN_AND_ADDRESS - 3, login="anna@example.test")
        with self.assertRaises(TooManySignInAttempts):
            self.limiter.check("anna@EXAMPLE.test", "198.51.100.1")

    def test_one_address_trying_many_logins_is_stopped(self) -> None:
        for number in range(MAX_PER_ADDRESS):
            self.limiter.failed(f"member-{number}", "198.51.100.1")
        with self.assertRaises(TooManySignInAttempts):
            self.limiter.check("someone-new", "198.51.100.1")
        self.limiter.check("someone-new", "198.51.100.2")

    def test_many_addresses_guessing_one_login_are_stopped(self) -> None:
        for number in range(MAX_PER_LOGIN):
            self.limiter.failed("anna", f"198.51.100.{number}")
        with self.assertRaises(TooManySignInAttempts):
            self.limiter.check("anna", "203.0.113.9")
        self.limiter.check("balint", "203.0.113.9")

    def test_a_success_clears_only_its_own_login_and_address(self) -> None:
        self._fail(MAX_PER_LOGIN_AND_ADDRESS - 1)
        self.limiter.succeeded("anna", "198.51.100.1")
        self._fail(MAX_PER_LOGIN_AND_ADDRESS - 1)
        self.limiter.check("anna", "198.51.100.1")

    def test_memory_stays_bounded(self) -> None:
        with mock.patch("finsync.core.sign_in_limits._MAX_KEYS", 30):
            for number in range(100):
                self.limiter.failed(f"made-up-{number}", f"192.0.2.{number}")
        self.assertLessEqual(len(self.limiter._failures), 30)


class SignInLimitApiTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.storage = FinSyncStorage(os.path.join(self.tempdir.name, "test.db"))
        self.storage.add_group_membership("user-a", "group-1")
        SessionService(self.storage).set_password("user-a", PASSWORD_A)
        self.clock = Clock()
        app = create_app(self.storage, limiter=SignInLimiter(clock=self.clock))
        self.client = TestClient(app, base_url="https://testserver")

    def tearDown(self) -> None:
        self.client.close()
        self.tempdir.cleanup()

    def _post(self, login: str, password: str):
        return self.client.post("/v1/session", json={"login": login, "password": password})

    def test_after_five_failures_even_the_right_password_gets_429_until_the_window_passes(self) -> None:
        for _ in range(MAX_PER_LOGIN_AND_ADDRESS):
            self.assertEqual(self._post("user-a", "wrong-password").status_code, 401)
        refused = self._post("user-a", PASSWORD_A)
        self.assertEqual(refused.status_code, 429)
        self.assertEqual(refused.headers["retry-after"], str(WINDOW_SECONDS))
        self.assertEqual(refused.json(), {"error": "Too many failed sign-in attempts. Try again later."})
        self.assertNotIn("set-cookie", refused.headers)
        self.clock.now += WINDOW_SECONDS
        self.assertEqual(self._post("user-a", PASSWORD_A).status_code, 200)

    def test_an_unknown_login_is_limited_the_same_way(self) -> None:
        answers = set()
        for login in ("user-a", "nobody"):
            for _ in range(MAX_PER_LOGIN_AND_ADDRESS):
                self._post(login, "wrong-password")
            refused = self._post(login, "wrong-password")
            answers.add((refused.status_code, refused.text, refused.headers["retry-after"]))
        self.assertEqual(len(answers), 1)  # 429 says nothing about whether the member exists.

    def test_a_refused_attempt_does_not_check_the_password(self) -> None:
        for _ in range(MAX_PER_LOGIN_AND_ADDRESS):
            self._post("user-a", "wrong-password")
        with mock.patch.object(sessions_module, "verify_password") as verify:
            self.assertEqual(self._post("user-a", PASSWORD_A).status_code, 429)
        verify.assert_not_called()

    def test_a_successful_sign_in_resets_the_count(self) -> None:
        for _ in range(MAX_PER_LOGIN_AND_ADDRESS - 1):
            self._post("user-a", "wrong-password")
        self.assertEqual(self._post("user-a", PASSWORD_A).status_code, 200)
        for _ in range(MAX_PER_LOGIN_AND_ADDRESS - 1):
            self.assertEqual(self._post("user-a", "wrong-password").status_code, 401)
        self.assertEqual(self._post("user-a", PASSWORD_A).status_code, 200)

    def test_the_openapi_schema_names_429_for_sign_in_only(self) -> None:
        paths = self.client.get("/openapi.json").json()["paths"]
        self.assertIn("429", paths["/v1/session"]["post"]["responses"])
        self.assertNotIn("429", paths["/v1/events"]["get"]["responses"])


if __name__ == "__main__":
    unittest.main()
