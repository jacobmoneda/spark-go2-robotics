# UTi260E thermal processing

`process.py` processes an original UNI-T UTi260E JPG or a directory of captures. It decodes a 256 × 192 matrix of camera-recorded temperature values in °C, extracts an embedded RGB JPEG when available, and writes heatmaps and statistics. `app.py` provides a Streamlit view of captures, hotspot thresholds and Low/Mid/High comparisons. `tools/analysis.py` is the recovered optional repeatability utility.

## Install

Run the processor and dashboard on the local PC. From this module directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows use `.venv\Scripts\Activate.ps1`. The primary dependencies are NumPy, matplotlib, pandas, Plotly and Streamlit. The fixture generator uses Pillow, which matplotlib also installs. See the [installation guide](../docs/installation_guide.md#thermal-processor) for the tested versions and wheelhouse instructions.

## Acquire and prepare data

1. Capture original radiometric JPGs. For a timed D1 inspection, use the camera’s onboard 10-second timelapse. Start it on the camera, then run the arm sequence. The 20-second pose holds typically yield about two frames per pose. Copy originals to the local PC over USB or Wi-Fi, preserving modification times.
2. Put each run in `inputs/<inspection>/` under this module. Supported extensions are `.jpg` and `.jpeg`. Folder processing reads immediate image files and skips nested directories.
3. For timestamp assignment, copy the corresponding D1 `pose_log.csv` to the same input folder. The format is `timestamp,event,pose` with matched `START` and `END` rows for `LOW`, `MID` and `HIGH`. Timestamps use `YYYY-MM-DD HH:MM:SS`, with no zone. Use a common local time zone and check the camera clock against the arm host. The processor uses file modification time. One log can cover several inspection runs if each frame falls inside the intended pose window. It can infer poses from filenames such as `LOW_00132E.jpg` when timestamps cannot assign a pose. A frame can remain `UNKNOWN`.

## Process and visualise

```bash
# Generates synthetic captures in a new directory for a self-contained run.
python examples/make_demo_capture.py inputs/demo
python process.py inputs/demo
python process.py inputs/demo/frame_0_0.jpg
python -m streamlit run app.py --server.address 127.0.0.1
python tools/analysis.py outputs/demo
```

Launch these commands from the module directory. The CLI accepts an explicit input path and writes to `outputs/<folder-or-file-stem>/` relative to the current directory. The dashboard enumerates child folders of `inputs/`, can process a selected inspection, and reads its result from `outputs/`. The single-image command uses the filename for pose assignment. Use folder mode to apply `pose_log.csv`.

| Output | Contents |
| --- | --- |
| `temperature_csv/*_temperature.csv` | Per-pixel camera temperature readings |
| `rgb_images/*_rgb.jpg` | Embedded RGB image when extracted |
| `heatmaps/*_heatmap.png` | Colour rendering of the temperature values |
| `summaries/*_summary.csv` | Frame metadata, min, max, mean, median, centre and peak above median |
| `inspection_summary.csv` | Per-image status, inferred pose, statistics and paths |
| `repeatability/` | Optional per-pose frame and pixel statistics, pairwise comparisons and difference plots. Compare repeat captures of the same scene and pose. |

The published thermal matrix comes from the original camera's embedded payload. Palette colours in rendered images are visual encodings. This module has no colour-based temperature estimator. RGB and thermal views are useful for comparison, with no calibrated image registration, spatial reconstruction or 3D thermal mapping. See [known limitations](../docs/known_limitations.md#thermal) for capture timing, calibration and format caveats.

## Test and troubleshoot

With the dependencies installed, run `python -m unittest discover -s tests/thermal_processing -v` from the checkout root. It uses synthetic payloads and tests temperature CSVs, pose matching, the dashboard processing path and repeatability outputs. Inspect per-frame `status` and `error` fields when a directory run finishes. A folder command can finish even if individual images failed. If extraction or pose matching fails, see the [troubleshooting guide](../docs/troubleshooting.md#thermal).
