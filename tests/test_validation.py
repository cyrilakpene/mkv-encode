import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_ROOT = ROOT / "usr" / "lib" / "mkv-encode"
sys.path.insert(0, str(MODULE_ROOT))

from interface.user_input.boundary import enforce_boundaries  # noqa: E402
from interface.user_input.primitive import (  # noqa: E402
    parse_bool,
    parse_time_to_seconds,
    validate_path,
)


class BoundaryTests(unittest.TestCase):
    def test_crf_range_accepts_boundary_values(self) -> None:
        enforce_boundaries(0.0, {"min": 0, "max": 51})
        enforce_boundaries(51.0, {"min": 0, "max": 51})

    def test_crf_range_rejects_out_of_range_values(self) -> None:
        with self.assertRaisesRegex(ValueError, "too low"):
            enforce_boundaries(-1.0, {"min": 0, "max": 51})
        with self.assertRaisesRegex(ValueError, "too high"):
            enforce_boundaries(100.0, {"min": 0, "max": 51})

    def test_choice_rejects_unknown_value(self) -> None:
        with self.assertRaisesRegex(ValueError, "invalid"):
            enforce_boundaries("x", {"choices": ["n", "ova", "special"]})


class PrimitiveTests(unittest.TestCase):
    def test_parse_bool_accepts_common_tokens(self) -> None:
        for value in ("yes", "y", "true", "1", "t"):
            self.assertTrue(parse_bool(value))
        for value in ("no", "n", "false", "0", "f"):
            self.assertFalse(parse_bool(value))

    def test_parse_bool_rejects_unknown_token(self) -> None:
        with self.assertRaises(ValueError):
            parse_bool("maybe")

    def test_parse_time_formats(self) -> None:
        self.assertEqual(parse_time_to_seconds("00:11:20"), 680)
        self.assertEqual(parse_time_to_seconds("11:20"), 680)
        self.assertEqual(parse_time_to_seconds("680"), 680)
        self.assertEqual(parse_time_to_seconds("invalid"), 0)

    def test_validate_path_requires_existing_file_and_extension(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            media = Path(directory) / "episode.mkv"
            media.write_bytes(b"fixture")

            self.assertEqual(
                validate_path(str(media), is_file=True, extensions=["mkv"]),
                str(media.resolve()),
            )

            wrong_extension = Path(directory) / "episode.txt"
            wrong_extension.write_text("fixture", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid file extension"):
                validate_path(
                    str(wrong_extension),
                    is_file=True,
                    extensions=["mkv", "mp4"],
                )

    def test_validate_path_rejects_missing_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.mkv"
            with self.assertRaisesRegex(ValueError, "System path not found"):
                validate_path(str(missing), is_file=True, extensions=["mkv"])


if __name__ == "__main__":
    unittest.main()
