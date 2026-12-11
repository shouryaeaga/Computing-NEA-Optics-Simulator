import unittest
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from objects.light_sources.PointSource import PointSource


class TestLightSource(unittest.TestCase):
    def test_set_wavelength_updates_emitted_rays(self):
        light_source = PointSource((0.0, 0.0), wavelength=550.0)

        light_source.set_wavelength(650.0)

        self.assertEqual(light_source.get_wavelength(), 650.0)
        self.assertTrue(light_source.get_emitted_rays())
        self.assertTrue(
            all(ray.get_wavelength() == 650.0 for ray in light_source.get_emitted_rays())
        )


if __name__ == "__main__":
    unittest.main()
