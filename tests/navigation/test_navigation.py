import ast
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

import yaml


ROOT = Path(__file__).resolve().parents[2]
NAV = ROOT / "navigation"
PACKAGE = NAV / "nav2/src/nav2_bringup"


class NavigationFilesTest(unittest.TestCase):
    def test_python_scripts_and_launch_files_parse_as_python_38(self):
        files = sorted(NAV.rglob("*.py"))
        self.assertTrue((NAV / "slam/scripts/time_sync_bridge.py").is_file())
        self.assertEqual(len(list((PACKAGE / "launch").glob("*.py"))), 8)
        for path in files:
            with self.subTest(path=path.name):
                ast.parse(path.read_text(encoding="utf-8"), feature_version=(3, 8))

    def test_configs_and_robot_model_xml_parse(self):
        yamls = sorted(NAV.rglob("*.yaml"))
        self.assertTrue(yamls)
        for path in yamls:
            with self.subTest(path=path.name):
                self.assertIsInstance(yaml.safe_load(path.read_text(encoding="utf-8")), dict)
        for path in (PACKAGE / "package.xml", *PACKAGE.rglob("*.urdf"),
                     *PACKAGE.rglob("*.model"), ROOT / "setup/navigation/cyclonedds_eth.xml.example"):
            with self.subTest(path=path.name):
                ET.parse(path)
        self.assertEqual(ET.parse(PACKAGE / "package.xml").findtext("name"), "nav2_bringup")

    def test_referenced_maps_are_portable_valid_pgm_files(self):
        for maps in (NAV / "slam/maps", PACKAGE / "maps"):
            for path in maps.glob("*.yaml"):
                with self.subTest(path=path.name):
                    image = Path(yaml.safe_load(path.read_text(encoding="utf-8"))["image"])
                    self.assertFalse(image.is_absolute())
                    with (maps / image).open("rb") as pgm:
                        self.assertEqual(pgm.readline().strip(), b"P5")
                        dimensions = pgm.readline()
                        while dimensions.startswith(b"#"):
                            dimensions = pgm.readline()
                        width, height = map(int, dimensions.split())
                        self.assertEqual(int(pgm.readline()), 255)
                        self.assertEqual(len(pgm.read()), width * height)

    def test_local_launch_references_and_cmake_install_directories_exist(self):
        cmake = (PACKAGE / "CMakeLists.txt").read_text(encoding="utf-8")
        install_dirs = re.findall(r"install\(DIRECTORY (\w+) DESTINATION", cmake)
        self.assertEqual(set(install_dirs), {"launch", "maps", "params", "urdf", "rviz", "worlds"})
        for directory in install_dirs:
            self.assertTrue((PACKAGE / directory).is_dir())

        roots = {"bringup_dir": PACKAGE, "launch_dir": PACKAGE / "launch"}
        for path in (PACKAGE / "launch").glob("*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                    continue
                if node.func.attr != "join" or not node.args:
                    continue
                base, *parts = node.args
                if isinstance(base, ast.Name) and base.id in roots:
                    if all(isinstance(part, ast.Constant) and isinstance(part.value, str) for part in parts):
                        asset = roots[base.id].joinpath(*(part.value for part in parts))
                        self.assertTrue(asset.exists(), f"{path.name}: {asset}")


if __name__ == "__main__":
    unittest.main()
