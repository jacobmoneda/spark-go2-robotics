# AUT × Spark Go2 Robotics

A technical handover for Auckland University of Technology and Spark NZ’s inspection prototype. The project evaluated Go2 LiDAR mapping and indoor navigation, positioning a thermal camera with the Unitree D1 arm, and extracting per-pixel temperature readings from UNI-T UTi260E captures.

The three modules run independently. The arm can write `pose_log.csv` for the thermal processor to read alongside images copied from the camera. Navigation does not start the arm, trigger the camera, or register temperature pixels to the SLAM map.

| Module | Hardware and environment | Handover status |
| --- | --- | --- |
| [Navigation](navigation/README.md) | Go2 Edu LiDAR, Jetson Orin Nano, Ubuntu 20.04, ROS 2 Foxy, CycloneDDS | Timestamp bridge, SLAM configurations and Nav2 launch overlay retained. The Go2 movement bridge and SDK worker are missing from the backup. |
| [D1 arm control](arm_control/README.md) | Unitree D1, Linux, C++17, Unitree SDK2 and compatible Cyclone DDS libraries | Inspection poses, keyboard control and teaching tools retained. Hardware execution and SDK-linked build still need verification. |
| [Thermal processing](thermal_processing/README.md) | UNI-T UTi260E for acquisition. Python and Streamlit for offline analysis. | JPG extraction, pose assignment, dashboard and repeatability analysis have offline tests. |

```text
navigation/
  slam/                  Timestamp bridge, mapper settings and synthetic map
  nav2/                  Go2 parameters and Foxy nav2_bringup ROS package
arm_control/             CMake project, controllers and generated DDS sources
thermal_processing/      CLI, dashboard, repeatability tool and fixture generator
setup/navigation/        ROS shell helper and CycloneDDS interface example
tests/                   Independent non-actuating checks for the three modules
docs/                    Operating guides, evidence, source inventory and handover
```

## Quick start

Run from the checkout root for the static arm and navigation checks. Navigation validation requires PyYAML.

```bash
python -m unittest discover -s tests/arm_control -v
python -m unittest discover -s tests/navigation -v
```

Use an independent Python environment to try the thermal pipeline with synthetic captures.

```bash
cd thermal_processing
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python examples/make_demo_capture.py inputs/demo
python process.py inputs/demo
python -m streamlit run app.py --server.address 127.0.0.1
```

On Windows, activate with `.venv\Scripts\Activate.ps1`. The [installation guide](docs/installation_guide.md) covers Foxy, the SDK2 toolchain and offline installation. The [operating guide](docs/operating_guide.md) starts with ROS sensing and ends at the movement validation gate.

## Handover references

- [System architecture and interfaces](docs/system_architecture.md)
- [Hardware requirements](docs/hardware_requirements.md)
- [Installation guide](docs/installation_guide.md) and [operating guide](docs/operating_guide.md)
- [Troubleshooting](docs/troubleshooting.md) and [known limitations](docs/known_limitations.md)
- [Project handover](docs/project_handover.md), [validation report](docs/validation_report.md) and [source inventory](docs/source_inventory.md)

Original captures, site maps, and pose graphs remain in the supplied backups. Third-party licensing is recorded in the [source inventory](docs/source_inventory.md). AUT and Spark retain the decision on sharing project source and data.
