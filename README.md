# AUT × Spark Go2 Robotics

An infrastructure inspection prototype using a Unitree Go2 Edu, D1 arm and UNI-T UTi260E thermal camera.

Start with the [project handover](docs/project_handover.md) for the work completed, test results and outstanding checks.

## Connect to the Go2

| Connection | SSH command |
| --- | --- |
| Wireless | `ssh unitree@172.16.9.203` |
| Wired | `ssh unitree@192.168.123.18` |

Use the Go2’s installed Unitree SDK2, DDS configuration and Python scripts. Keep the ROS and SDK processes separate. [Operating guide](docs/operating_guide.md#1-connect-and-configure-ros)

| Module | Where it runs | Workflow |
| --- | --- | --- |
| [Navigation](navigation/README.md) | Go2, `/home/unitree/go2_slam_ws` | Timestamp synchronisation, SLAM, AMCL and Nav2 on ROS 2 Foxy. |
| [D1 arm](arm_control/README.md) | Go2, `/home/unitree/D1_arm_recordnreplay` | Position the camera and log Low, Mid and High inspection windows. |
| [Thermal processing](thermal_processing/README.md) | Local PC, `thermal_processing/` | Extract temperatures from original UTi260E JPGs and match captures to `pose_log.csv`. |

## Quick start

Run the [thermal demo](thermal_processing/README.md#process-and-visualise) with synthetic captures, or follow the [installation guide](docs/installation_guide.md) to build the Nav2 overlay and D1 tools.

## Handover references

- [Architecture](docs/system_architecture.md) and [hardware](docs/hardware_requirements.md)
- [Troubleshooting](docs/troubleshooting.md) and [known limitations](docs/known_limitations.md)
- [Validation report](docs/validation_report.md) and [source inventory](docs/source_inventory.md)
