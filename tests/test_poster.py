from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "make_color_stamp_poster.py"


class PosterCliTests(unittest.TestCase):
    def test_generates_aligned_color_window_on_grayscale_background(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            source = temp / "source.png"
            output = temp / "poster.png"

            image = Image.new("RGB", (900, 900))
            pixels = image.load()
            for y in range(image.height):
                for x in range(image.width):
                    pixels[x, y] = (x % 251, y % 239, (x + y) % 233)
            image.save(source)

            completed = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(source),
                    str(output),
                    "--canvas-width",
                    "800",
                    "--canvas-height",
                    "800",
                    "--stamp-mode",
                    "square",
                    "--stamp-width",
                    "0.5",
                    "--stamp-center-x",
                    "0.5",
                    "--stamp-center-y",
                    "0.5",
                    "--no-text",
                ],
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(completed.returncode, 0, completed.stderr)
            with Image.open(output) as poster:
                self.assertEqual(poster.size, (800, 800))
                self.assertEqual(poster.mode, "RGB")
                outside = poster.getpixel((40, 40))
                inside = poster.getpixel((400, 400))
                self.assertEqual(outside[0], outside[1])
                self.assertEqual(outside[1], outside[2])
                self.assertTrue(len(set(inside)) > 1)

    def test_rejects_non_png_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            source = temp / "source.png"
            Image.new("RGB", (700, 700), (20, 100, 180)).save(source)
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), str(temp / "poster.jpg")],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(completed.returncode, 0)
            self.assertIn(".png", completed.stderr)


if __name__ == "__main__":
    unittest.main()
