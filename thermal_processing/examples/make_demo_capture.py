"""Create fictional UTi260E-like files for offline software testing."""

import argparse
from datetime import datetime, timedelta
from io import BytesIO
import os
from pathlib import Path
from struct import pack

from PIL import Image


def encoded_jpeg(colour):
    buffer = BytesIO()
    Image.new("RGB", (32, 24), colour).save(buffer, format="JPEG")
    return buffer.getvalue()


def make_demo_capture(directory):
    directory.mkdir(parents=True, exist_ok=False)
    jpegs = encoded_jpeg((30, 80, 170)) + encoded_jpeg((160, 110, 55))
    start = datetime(2026, 1, 15, 12)
    rows = ["timestamp,event,pose"]

    for index, pose in enumerate(("LOW", "MID", "HIGH")):
        pose_start = start + timedelta(minutes=index)
        pose_end = pose_start + timedelta(seconds=20)
        rows.extend((f"{pose_start},START,{pose}", f"{pose_end},END,{pose}"))
        for repeat in range(2):
            # One focal hot pixel makes summary and repeatability checks informative.
            background = 22.0 + index + repeat * 0.5
            payload = pack(">f4x", background) * (256 * 192 - 1)
            payload += pack(">f4x", background + 8.0)
            image = directory / f"frame_{index}_{repeat}.jpg"
            image.write_bytes(jpegs + bytes(4) + payload)
            timestamp = (pose_start + timedelta(seconds=5 + repeat)).timestamp()
            os.utime(image, (timestamp, timestamp))

    (directory / "pose_log.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new output directory")
    make_demo_capture(parser.parse_args().directory)
