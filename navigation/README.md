# Go2 navigation

ROS 2 Foxy on Ubuntu 20.04 with CycloneDDS, SLAM Toolbox, Nav2 and PointCloud-to-LaserScan.

| Path | Purpose |
| --- | --- |
| `slam/scripts/time_sync_bridge.py` | Synchronises Go2 odometry, scan and cloud stamps. Publishes `odom → base_link`. |
| `slam/config/go2_mapping.yaml` | Maps from `/scan_synced`. |
| `slam/maps/` | Synthetic map for map-loading checks. |
| `nav2/config/go2_nav2.yaml` | Go2 parameters. The runbook shows how to give AMCL the corrected scan. |
| `nav2/src/nav2_bringup/` | Foxy Nav2 launch overlay, package version 0.4.7. |

## Run and test

On the Go2, run navigation from `/home/unitree/go2_slam_ws` with the deployed SDK2, DDS configuration and Python scripts. Run the movement bridge in the ROS environment and the SDK worker in its separate environment. [SSH and run sequence](../docs/operating_guide.md#1-connect-and-configure-ros)

Use the [installation guide](../docs/installation_guide.md#navigation) to rebuild the overlay. For offline checks, install PyYAML and run `python -m unittest discover -s tests/navigation -v` from the checkout root.

On Foxy, use `ros2 launch nav2_bringup localization_launch.py --show-args` and `ros2 launch nav2_bringup navigation_launch.py --show-args` to check the launch dependencies. Test planning and `/cmd_vel` on an isolated graph with actuators disconnected. Follow the [movement checks](../docs/project_handover.md#navigation-movement-handoff) before any supervised motion. [Troubleshooting](../docs/troubleshooting.md#navigation)
