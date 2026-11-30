# Validation report

Validation date is 30 November 2026. The workstation was Windows with Python 3.12.4, CMake 4.2.3 and MSVC 19.51. No robot, arm or camera was operated.

| Check | Result |
| --- | --- |
| Source completeness | Included the timestamp bridge, matching SLAM mapping and Nav2 parameters, all eight Nav2 launchers and supporting assets, the D1 inspection controller and its two DDS message types, plus the thermal app and processor. The repeatability tool matches its recovered local Git blob. The Go2’s deployed movement scripts, SDK2 and DDS profile were outside the Windows validation scope. |
| Navigation Python, YAML/XML and file references | Four offline navigation checks passed. They parse all included navigation Python files using Python 3.8 syntax, read YAML and XML/model files, verify PGM raster sizes and relative image references, and check package install directories and local launch references. Foxy dependencies and asset references were inspected. |
| ROS shell helper | `bash -n setup/navigation/setup_env.sh` passed. Sourcing it against the deployed Foxy installation still needs a runtime test. |
| Navigation runtime and overlay build | Blocked on this host. The Nav2 CMake attempt could not find `ament_cmake`. `ros2` and `colcon` were unavailable. The runbook's ROS command chain, DDS transport, runtime topic QoS and robot sensor calibration still need a Foxy deployment or replay test. |
| D1 CMake | Configure and generation passed with MSVC. The original static test covered all eight targets. The current layout check covers the single inspection target and its DDS files. Compiling `multiple_joint_angle_control` reached all three source files, then stopped at missing Unitree SDK2 and Cyclone DDS headers on the Windows host. Linux linking and all hardware operations remain unverified. |
| Thermal extraction and repeatability | A six-frame synthetic fixture passed the radiometric decode, expected 192 × 256 shape and values, timestamp-based Low/Mid/High grouping, RGB extraction, CSV and heatmap generation, and repeatability checks. Three local original sample captures also processed successfully with RGB extraction and recognised poses. The sample captures and test output files stayed outside the repository. |
| Thermal dashboard | The Streamlit `AppTest` processed all six fixture frames through the UI and rendered the inspection without exceptions. Streamlit emitted an inherited warning about the threshold widget's default and session state. |
| Thermal legacy console | The first console test exposed a `UnicodeEncodeError` on the progress label for delta temperature, causing processed frames to be reported as failures. Fixture generation, folder processing, single-frame processing and the repeatability CLI subsequently passed with ASCII stdout. |
| Sample map and thermal data | Both included occupancy map pairs resolve to bundled images. The thermal fixture is generated locally. The repository contains no original site map, original camera image, inspection pose log, project dataset or raw graph. |
| Documentation and copied source | All consolidated Python sources parsed. Fifty local documentation links and anchors resolved. Forty-three copied files matched the original working copies byte for byte, and the recovered thermal analysis matched its Git blob. |
| Preservation of original trees | All writes targeted the new repository or temporary test folders. The original Git worktree statuses matched the initial inspection. SHA-256 matched for all 635 original-tree files across the two final audit snapshots. The earliest manifest was unavailable after its command sandbox exited, so the full-tree hash comparison covers the final audit period. |
| Repository hygiene | The staged tree passed a scan for common credential formats and excluded build artefacts, cached binaries, inspection CSVs, camera captures and pose graphs. The two occupancy rasters were the synthetic fixture and the bundled TurtleBot3 map. |

Prepare an independent venv from the thermal requirements for routine use. The workstation’s shared Python environment had pre-existing NumPy version conflicts with OpenCV and SciPy, which are outside this repository's dependency list. The [installation guide](installation_guide.md) records the versions used in the successful thermal checks.

## Go2 test results

The 6 November inspection tested the timed D1 sequence and repeated thermal captures at the same location. Repeatability was assessed qualitatively. The 19 November Go2 tests covered mapping, relative localisation and map saving. Later tests demonstrated path planning and velocity commands. Distorted walls and unreliable localisation limited physical navigation. Independent stopping, controller takeover and end-to-end motion still need testing. See the Go2 test log (`Research.pdf`, pp. 1 and 3).

## Final offline check

The final Windows check passed four navigation tests, one arm build layout test and two thermal workflow tests. CMake generated the single D1 controller target. The review also checked 47 local Markdown links and the Bash syntax of 22 handover examples and the setup script. Foxy runtime, the Linux SDK-linked arm build and Go2 hardware tests remain open.

## Repeatable checks

From the repository root, with Python dependencies installed for the relevant check:

```bash
python -m unittest discover -s tests/navigation -v
python -m unittest discover -s tests/arm_control -v
python -m unittest discover -s tests/thermal_processing -v
bash -n setup/navigation/setup_env.sh
```

The Streamlit test requires a local asyncio loopback socket on Windows. The ROS command references and CMake targets have deployment confirmation steps in the [installation guide](installation_guide.md) and [operating guide](operating_guide.md).

## Outstanding verification

- Rebuild the overlay and validate LiDAR, timestamps, map loading, AMCL and the Nav2 actions on Foxy with approved replay or simulation.
- Run the [dry-run checklist](project_handover.md#navigation-movement-handoff) using the Go2’s deployed scripts. Verify physical stopping and controller takeover before supervised movement.
- Build and link the D1 controller on the Linux SDK image. In a supervised test, check feedback, poses, gripper operation, camera retention and the independent stop.
- Validate any thermometry accuracy claims against a known reference and controlled measurement conditions. Successful format decoding establishes extraction, not measurement accuracy.
