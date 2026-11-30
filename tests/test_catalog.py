import json
import tempfile
import unittest
from pathlib import Path

from scripts.catalog import ROOT, build
from schema import CommunityDapp, CatalogDocument


class CatalogTests(unittest.TestCase):
    def test_catalog_is_current(self):
        self.assertEqual(build(), (ROOT / "catalog.json").read_text())

    def test_filename_must_match_id(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = json.loads((ROOT / "TEMPLATE.json").read_text())
            (Path(directory) / "wrong.json").write_text(json.dumps(sample))
            with self.assertRaises(ValueError):
                build(Path(directory))

    def test_operator_controls_and_bad_destinations_are_rejected(self):
        sample = json.loads((ROOT / "TEMPLATE.json").read_text())
        for changes in (
            {"featured": True}, {"enabled_in": ["prod"]}, {"ios_requires_distribution": False},
            {"url": "https://user@project.example"}, {"url": "http://project.example"},
            {"url": "https://127.0.0.1"}, {"id": "../escape"},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                CommunityDapp.model_validate({**sample, **changes})

    def test_duplicate_entries_are_rejected(self):
        sample = json.loads((ROOT / "TEMPLATE.json").read_text())
        with self.assertRaises(ValueError):
            CatalogDocument.model_validate({"version": 1, "dapps": [sample, sample]})

    def test_disguised_local_hosts_are_rejected(self):
        sample = json.loads((ROOT / "TEMPLATE.json").read_text())
        for url in (
            "https://0x7f.0x0.0x0.0x1", "https://０ｘ７ｆ.０ｘ０.０ｘ０.０ｘ１",
            "https://0x7f.0x0.0x0.0x1。", "https://0177.0.0.01",
            "https://0x7f.0x0.0x0.0x", "https://example.ｌｏｃａｌ",
        ):
            with self.subTest(url=url), self.assertRaises(ValueError):
                CommunityDapp.model_validate({**sample, "url": url})


    def test_idn_urls_use_browser_canonical_hostnames(self):
        sample = json.loads((ROOT / "TEMPLATE.json").read_text())
        for submitted, canonical in (
            ("https://bücher.example/path?q=1#section", "https://xn--bcher-kva.example/path?q=1#section"),
            ("https://faß.example", "https://xn--fa-hia.example"),
            ("https://ＢÜＣＨＥＲ.example。:443/a", "https://xn--bcher-kva.example/a"),
            ("https://xn--bcher-kva.example", "https://xn--bcher-kva.example"),
            ("https://bücher.example:8443", "https://xn--bcher-kva.example:8443"),
        ):
            with self.subTest(submitted=submitted):
                entry = CommunityDapp.model_validate({**sample, "url": submitted})
                self.assertEqual(entry.url, canonical)
                self.assertEqual(
                    CommunityDapp.model_validate({**sample, "dev_url": submitted}).dev_url,
                    canonical,
                )

    def test_unicode_and_punycode_destinations_are_duplicates(self):
        sample = json.loads((ROOT / "TEMPLATE.json").read_text())
        with self.assertRaises(ValueError):
            CatalogDocument.model_validate({"version": 1, "dapps": [
                {**sample, "id": "unicode", "url": "https://bücher.example"},
                {**sample, "id": "ascii", "url": "https://xn--bcher-kva.example"},
            ]})
