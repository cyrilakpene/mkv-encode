import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_ROOT = ROOT / "usr" / "lib" / "mkv-encode"
sys.path.insert(0, str(MODULE_ROOT))

from core.shared.profile_selector.dna_evaluator import evaluate_dna  # noqa: E402


class ProfileTests(unittest.TestCase):
    def test_dolby_vision_profiles_use_hdr_branch(self) -> None:
        for profile in (5, 7, 8):
            with self.subTest(profile=profile):
                self.assertEqual(
                    evaluate_dna({"dovi_profile": profile}),
                    "DOLBY_VISION_HDR",
                )

    def test_standard_or_unknown_dolby_profile_uses_sdr_branch(self) -> None:
        for probe in ({}, {"dovi_profile": None}, {"dovi_profile": 4}):
            with self.subTest(probe=probe):
                self.assertEqual(
                    evaluate_dna(probe),
                    "STANDARD_SDR_BT709",
                )


class PackagedConfigTests(unittest.TestCase):
    def test_templates_are_valid_json(self) -> None:
        import json

        template_dir = ROOT / "usr" / "share" / "mkv-encode" / "templates"
        for name in ("config.json", "encode.json"):
            with self.subTest(name=name):
                with (template_dir / name).open("r", encoding="utf-8") as handle:
                    payload = json.load(handle)
                self.assertIsInstance(payload, dict)


if __name__ == "__main__":
    unittest.main()
