from pathlib import Path
import re
import unittest


ARM = Path(__file__).resolve().parents[2] / "arm_control"


class ArmBuildLayoutTest(unittest.TestCase):
    def test_inspection_controller_has_sources_and_matching_dds_objects(self):
        cmake = (ARM / "CMakeLists.txt").read_text(encoding="utf-8")
        targets = dict(re.findall(r"add_executable\((\w+)\s+([^)]*)\)", cmake))
        self.assertEqual(set(targets), {"multiple_joint_angle_control"})

        sources = set(targets["multiple_joint_angle_control"].split())
        controller = "src/multiple_joint_angle_control.cpp"
        main = (ARM / controller).read_text(encoding="utf-8")
        messages = re.findall(r'#include "msg/(\w+)\.hpp"', main)
        self.assertEqual(set(messages), {"ArmString_", "PubServoInfo_"})
        self.assertEqual(sources, {controller, *(f"src/msg/{message}.cpp" for message in messages)})

        for source in sources:
            self.assertTrue((ARM / source).is_file(), source)
        for message in messages:
            self.assertTrue((ARM / f"src/msg/{message}.hpp").is_file(), message)


if __name__ == "__main__":
    unittest.main()
