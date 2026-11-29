from pathlib import Path
import re
import unittest


ARM = Path(__file__).resolve().parents[2] / "arm_control"


class ArmBuildLayoutTest(unittest.TestCase):
    def test_all_demos_have_sources_and_matching_dds_objects(self):
        cmake = (ARM / "CMakeLists.txt").read_text(encoding="utf-8")
        targets = dict(re.findall(r"add_executable\((\w+)\s+([^)]*)\)", cmake))
        demos = {path.stem for path in (ARM / "src").glob("*.cpp")}
        self.assertEqual(set(targets), demos)
        self.assertEqual(len(targets), 8)
        for target, sources in targets.items():
            with self.subTest(target=target):
                source_files = sources.split()
                for source in source_files:
                    self.assertTrue((ARM / source).is_file(), source)
                main = (ARM / f"src/{target}.cpp").read_text(encoding="utf-8")
                for message in re.findall(r'#include "msg/(\w+)\.hpp"', main):
                    self.assertIn(f"src/msg/{message}.cpp", source_files)


if __name__ == "__main__":
    unittest.main()
