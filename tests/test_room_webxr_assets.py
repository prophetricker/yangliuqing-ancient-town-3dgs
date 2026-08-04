import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RoomWebXRAssetsTest(unittest.TestCase):
    def test_scene_and_webxr_files_are_present(self):
        self.assertTrue((ROOT / "quest-webxr" / "index.html").exists())
        self.assertTrue((ROOT / "quest-webxr" / "src" / "main.js").exists())
        self.assertTrue((ROOT / "quest-webxr" / "src" / "ply.js").exists())

    def test_webxr_page_uses_local_runtime_assets(self):
        html = (ROOT / "quest-webxr" / "index.html").read_text(encoding="utf-8")
        main = (ROOT / "quest-webxr" / "src" / "main.js").read_text(encoding="utf-8")
        self.assertIn('"three": "./vendor/three.module.js"', html)
        self.assertIn("VRButton.js", main)
        self.assertIn("parseBinaryPly", main)
        self.assertIn("room_points.ply", (ROOT / "quest-webxr" / "scene.json").read_text(encoding="utf-8"))

    def test_default_observation_point_is_center(self):
        config = json.loads((ROOT / "quest-webxr" / "scene.json").read_text(encoding="utf-8"))
        self.assertEqual(config["defaultPoint"], "center")
        self.assertEqual(config["points"]["center"]["position"], [0, 1.6, 0])


if __name__ == "__main__":
    unittest.main()
