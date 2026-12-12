"""The API can also hand out the built web app (`--web-dir`), as the live demo does (ADR 0016)."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from fastapi.testclient import TestClient

from finsync.api import create_app
from finsync.storage import FinSyncStorage


class WebAppServingTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        root = Path(self.tempdir.name)
        self.web = root / "dist"
        (self.web / "assets").mkdir(parents=True)
        (self.web / "index.html").write_text("<!doctype html><title>FinSync</title>", encoding="utf-8")
        (self.web / "assets" / "app-1a2b.js").write_text("console.log(1)", encoding="utf-8")
        (self.web / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        (root / "secret.txt").write_text("outside the web folder", encoding="utf-8")
        self.storage = FinSyncStorage(str(root / "test.db"))

    def client(self, **options: object) -> TestClient:
        return TestClient(create_app(self.storage, web_dir=self.web, **options), base_url="https://testserver")

    def test_files_are_served_and_app_routes_fall_back_to_index(self) -> None:
        client = self.client()
        asset = client.get("/assets/app-1a2b.js")
        self.assertEqual(asset.status_code, 200)
        self.assertIn("immutable", asset.headers["cache-control"])
        self.assertEqual(client.get("/robots.txt").text, "User-agent: *\nDisallow: /\n")
        for path in ("/", "/events/12", "/review"):
            response = client.get(path)
            self.assertEqual(response.status_code, 200, path)
            self.assertIn("<title>FinSync</title>", response.text)
            self.assertEqual(response.headers["cache-control"], "no-cache")

    def test_head_is_answered_like_get(self) -> None:
        response = self.client().head("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.text, "")

    def test_the_api_keeps_its_answers(self) -> None:
        client = self.client()
        self.assertEqual(client.get("/v1/events").status_code, 401)
        self.assertEqual(client.get("/v1/no-such-route").json(), {"error": "Not Found"})
        self.assertEqual(client.get("/openapi.json").status_code, 200)
        self.assertNotIn("/{path}", client.get("/openapi.json").json()["paths"])

    def test_no_file_outside_the_web_folder_is_served(self) -> None:
        client = self.client()
        for path in ("/../secret.txt", "/%2e%2e/secret.txt", "/assets/..%2f..%2fsecret.txt"):
            self.assertNotIn("outside the web folder", client.get(path).text, path)

    def test_noindex_header_only_when_asked(self) -> None:
        self.assertNotIn("x-robots-tag", self.client().get("/").headers)
        self.assertEqual(self.client(noindex=True).get("/v1/events").headers["x-robots-tag"], "noindex, nofollow")

    def test_a_folder_without_index_is_refused(self) -> None:
        (self.web / "index.html").unlink()
        with self.assertRaises(ValueError):
            create_app(self.storage, web_dir=self.web)


if __name__ == "__main__":
    unittest.main()
