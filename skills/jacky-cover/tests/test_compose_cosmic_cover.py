import json
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import compose_cosmic_cover as cosmic


class TestComposeCosmicCover(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.tmp = Path(self.td.name)
        # Synthetic cosmic landscape (3:2) and portrait (3:4) scenes
        self.land_path = self.tmp / "scene-land.png"
        self.port_path = self.tmp / "scene-port.png"
        Image.new("RGB", (1536, 1024), (16, 30, 46)).save(self.land_path)
        Image.new("RGB", (1024, 1536), (16, 30, 46)).save(self.port_path)
        self.text_cfg = {
            "lines": [
                {"text": "Orca+Neon", "emphasis": "+"},
                {"text": "王炸组合", "emphasis": "王炸组合"},
                {"text": "太香了"},
            ]
        }

    def tearDown(self):
        self.td.cleanup()

    def test_landscape_16x9_uses_y_perspective(self):
        out = self.tmp / "cover-16x9.png"
        report = cosmic.compose("16x9", self.land_path, self.text_cfg, out)
        self.assertTrue(out.is_file())
        with Image.open(out) as im:
            self.assertEqual(im.size, (1920, 1080))
        self.assertEqual(report["placement"], "left_perspective_3d")
        self.assertAlmostEqual(report["perspective_angle_deg"], 18.0)
        self.assertEqual(report["font_file"], "assets/fonts/Alibaba-PuHuiTi-Bold.ttf")
        # Title stays within left half with margin
        self.assertLess(report["title_bbox"][2], 1920 * 0.52)

    def test_landscape_4x3_protects_dominant_title_width(self):
        out = self.tmp / "cover-4x3.png"
        report = cosmic.compose("4x3", self.land_path, self.text_cfg, out)
        self.assertTrue(out.is_file())
        with Image.open(out) as im:
            self.assertEqual(im.size, (1440, 1080))
        self.assertEqual(report["placement"], "left_perspective_3d")
        self.assertAlmostEqual(report["perspective_angle_deg"], 18.0)
        # Main title lines stay prominently large
        self.assertGreaterEqual(report["title_sizes"][1], 140)
        self.assertLess(report["title_bbox"][2], 1440 * 0.54)

    def test_portrait_3x4_is_straight_horizontal_at_bottom(self):
        out = self.tmp / "cover-3x4.png"
        # Even if caller passes an angle override, 3:4 must stay 0 deg straight horizontal
        report = cosmic.compose("3x4", self.port_path, self.text_cfg, out, angle_override=20.0)
        self.assertTrue(out.is_file())
        with Image.open(out) as im:
            self.assertEqual(im.size, (1080, 1440))
        self.assertEqual(report["placement"], "bottom_straight_horizontal")
        self.assertEqual(report["perspective_angle_deg"], 0.0)
        # Placed cleanly in bottom half
        self.assertGreater(report["title_bbox"][1], 1440 * 0.55)
        self.assertLess(report["title_bbox"][3], 1440)

    def test_perspective_foreshortens_width(self):
        base = Image.new("RGBA", (400, 200), (255, 255, 255, 255))
        tilted = cosmic.apply_y_perspective(base, angle_deg=18.0)
        self.assertLess(tilted.width, base.width)
        self.assertEqual(tilted.height, base.height)


if __name__ == "__main__":
    unittest.main()
