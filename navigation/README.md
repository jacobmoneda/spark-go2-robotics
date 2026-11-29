# Go2 navigation

This module takes Go2 LiDAR odometry and scans through ROS 2 Foxy for mapping, map loading, AMCL localisation, and Nav2 planning and command inspection. See the [operating guide](../docs/operating_guide.md) for the terminal-by-terminal sequence and [architecture](../docs/system_architecture.md) for topic and process boundaries.

| Path | Role |
| --- | --- |
| `slam/scripts/time_sync_bridge.py` | Sets a single offset from the first correctly framed odometry message. It republishes corrected odometry, raw LaserScan and deskewed cloud timestamps, and publishes matching `odom → base_link` TF. |
| `slam/config/go2_mapping.yaml` | SLAM Toolbox mapping with `/scan_synced`, `map`, `odom` and `base_link`. |
| `slam/maps/` | Synthetic example map. Store approved working maps under `navigation/local/maps/`. |
| `nav2/config/go2_nav2.yaml` | Original Go2 Nav2 parameters. Costmaps use `/scan_synced`, Nav2 uses `/odom_synced`, and AMCL has a legacy `scan_topic: scan`. The operating guide derives a local parameter file for synchronised AMCL. |
| `nav2/src/nav2_bringup/` | Complete local `nav2_bringup` package overlay from the backup, including the launch files and their assets. Package manifest version 0.4.7. |
| `../setup/navigation/` | Newly written Foxy shell helper and CycloneDDS example. Robot interface, ROS domain and any discovery settings come from the deployment owner. |

## Install and configure

Use Ubuntu 20.04 with ROS 2 Foxy, CycloneDDS RMW, SLAM Toolbox, Navigation2, RViz, the PointCloud-to-LaserScan converter and `colcon`. Use the existing Go2/Jetson image as the reference environment. The [installation guide](../docs/installation_guide.md#navigation) lists packages and overlay commands. The [operating guide](../docs/operating_guide.md#1-connect-and-configure-ros) covers SSH and DDS. Leave Unitree SDK2 in its own process and environment if the original worker is recovered.

From the checkout root, start the bridge in a configured ROS shell:

```bash
source setup/navigation/setup_env.sh
python3 navigation/slam/scripts/time_sync_bridge.py
```

In additional configured ROS shells, check `/utlidar/robot_odom`, `/odom_synced` and TF before mapping. If `/scan` has no publisher, the operating guide shows how to convert the Go2 point cloud. The [troubleshooting guide](../docs/troubleshooting.md#navigation) covers discovery, TF, timestamps, localisation, lifecycle and controller output.

## Test and understand the movement boundary

From the checkout root run `python -m unittest discover -s tests/navigation -v` with PyYAML installed. The test suite validates Python 3.8 syntax, parameter and model files, and PGM map references. On Foxy, run `ros2 launch nav2_bringup localization_launch.py --show-args` and `ros2 launch nav2_bringup navigation_launch.py --show-args` to check overlay and launch dependencies without starting nodes. Follow the offline operating sequence to exercise the planner and observe `/cmd_vel` with actuators disconnected.

The backup contains no `nav2_movement_bridge.py`, `sdk_remote_worker.py`, `remote_monitor.py` or `amcl_monitor.py`. The bundled Nav2 stack can still generate `/cmd_vel`. Keep it on an isolated graph for controller tests. The [handover](../docs/project_handover.md#navigation-movement-handoff) records the required dry-run, override, watchdog and rearming checks for the recovered implementation. See [known limitations](../docs/known_limitations.md#navigation) for mapping artefacts and AMCL issues.
