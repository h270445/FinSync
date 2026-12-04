"""Masking people's names before the LLM call (ADR 0015). Every name and shop here is made up."""

from __future__ import annotations

import csv
from pathlib import Path
import unittest

from finsync.categorization.masking import GIVEN_NAMES, MASK, mask_names

DATA = Path(__file__).parent / "data"


class MaskNamesTest(unittest.TestCase):
    def test_names_are_masked(self) -> None:
        cases = {
            # Sole trader with the marker, in the shapes banks print.
            "MINTA JANOS EV": "[NAME] EV",
            "Minta János e.v. fodrászat": "[NAME] e.v. fodrászat",
            "FODRASZAT MINTA J. EV": "FODRASZAT [NAME] EV",
            "PELDA K. E.V.": "[NAME] E.V.",
            "egyéni vállalkozó Minta Pál": "egyéni vállalkozó [NAME]",
            # Card terminals of small traders.
            "SumUp *Minta Anna": "SumUp *[NAME]",
            "SUMUP *MINTA ANNA": "SUMUP *[NAME]",
            # Transfers, family name first or last, with two given names.
            "-12 000 Ft, Minta Anna Beata": "-12 000 Ft, [NAME]",
            "+1 500 Ft, Minta Bela": "+1 500 Ft, [NAME]",
            "To Anna Minta, card": "To [NAME], card",
            "Átutalás Minta Péter részére": "Átutalás [NAME] részére",
            "Dr. Minta Anna fogorvos": "Dr. [NAME] fogorvos",
            # A shop named after a given name keeps its kind.
            "FODRASZAT ANNA": "FODRASZAT [NAME]",
            "ANNA CUKRASZDA": "[NAME] CUKRASZDA",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                masked = mask_names(text)
                self.assertEqual(masked.text, expected)
                self.assertEqual(masked.names, 1)

    def test_texts_without_names_are_unchanged(self) -> None:
        for text in (
            None, "", "Parkolás", "ebéd a menzán", "PELDABOLT KFT 12. uzlet", "SPAR-123", "VIRAG BOLT",
            "MOL EV TOLTES", "-990 Ft vásárlás a SPAR-123 boltban.", "Netflix.com", "Rezsi: villany",
        ):
            with self.subTest(text=text):
                self.assertEqual(mask_names(text).text, text)
                self.assertEqual(mask_names(text).names, 0)

    def test_two_names_in_one_text(self) -> None:
        masked = mask_names("Minta Anna, Pelda Peter")
        self.assertEqual((masked.text, masked.names), ("[NAME], [NAME]", 2))

    def test_accents_and_case_do_not_matter(self) -> None:
        for spelling in ("Minta József", "MINTA JOZSEF", "minta józsef".title()):
            with self.subTest(spelling=spelling):
                self.assertEqual(mask_names(spelling).text, MASK)

    def test_nouns_that_are_also_names_are_not_in_the_list(self) -> None:
        for noun in ("VIRAG", "ROZSA", "IBOLYA", "HAJNAL"):
            self.assertNotIn(noun, GIVEN_NAMES)

    def test_the_measured_dataset_changes_in_three_records_only(self) -> None:
        """The 200-record categorization dataset of the 2026-11-24 measurement: names are masked in
        three records (a hairdresser named Anna), and the word that tells the category stays."""
        with (DATA / "categorization_eval.csv").open(encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        changed = {
            row["item_id"]: mask_names(row["description"]).text
            for row in rows
            if mask_names(row["description"]).names or mask_names(row["merchant"]).names
        }
        self.assertEqual(sorted(changed), ["C0063", "C0160", "C0170"])
        self.assertTrue(all("FODRASZAT [NAME]" in text for text in changed.values()))


if __name__ == "__main__":
    unittest.main()
