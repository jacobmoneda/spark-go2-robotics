from contextlib import contextmanager
import csv
import os
from pathlib import Path
import sys
import tempfile
import unittest

import matplotlib
import numpy as np
from streamlit.testing.v1 import AppTest


THERMAL = Path(__file__).resolve().parents[2] / "thermal_processing"
sys.path.insert(0, str(THERMAL))
matplotlib.use("Agg")

from examples.make_demo_capture import make_demo_capture
from process import extract_temperature_matrix, process_inspection
from tools.analysis import analyse_repeatability


@contextmanager
def working_directory(path):
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


class ThermalWorkflowTest(unittest.TestCase):
    def test_process_and_analyse_timed_frames(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            captures = workspace / "demo"
            output = workspace / "outputs/demo"
            make_demo_capture(captures)
            frame = extract_temperature_matrix(captures / "frame_0_0.jpg")
            self.assertEqual(frame.shape, (192, 256))
            self.assertEqual(frame[0, 0], 22.0)
            self.assertEqual(frame[-1, -1], 30.0)

            rows = process_inspection(captures, output)
            self.assertEqual([row["status"] for row in rows], ["OK"] * 6)
            self.assertEqual([row["pose"] for row in rows], ["LOW", "LOW", "MID", "MID", "HIGH", "HIGH"])
            self.assertTrue(np.allclose(np.loadtxt(output / "temperature_csv/frame_0_0_temperature.csv", delimiter=","), frame))
            for subdirectory in ("temperature_csv", "heatmaps", "rgb_images", "summaries"):
                self.assertEqual(len(list((output / subdirectory).iterdir())), 6)
            with (output / "inspection_summary.csv").open(newline="", encoding="utf-8") as summary:
                self.assertEqual(len(list(csv.DictReader(summary))), 6)

            results = analyse_repeatability(output)
            self.assertEqual(len(results["pairwise"]), 3)
            self.assertTrue((output / "repeatability/pixel_repeatability_summary.csv").is_file())

    def test_dashboard_processes_and_displays_an_inspection(self):
        with tempfile.TemporaryDirectory() as temp, working_directory(temp):
            make_demo_capture(Path("inputs/demo"))
            app = AppTest.from_file(str(THERMAL / "app.py"), default_timeout=45).run()
            self.assertEqual(len(app.exception), 0)
            app.button[0].click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.success[0].value, "Processed 6 of 6 images successfully.")
            self.assertTrue(Path("outputs/demo/inspection_summary.csv").is_file())


if __name__ == "__main__":
    unittest.main()
