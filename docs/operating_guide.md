# Operating guide

Use the Go2 for sensor checks. Run planner and controller tests with replay or simulation on an isolated ROS graph and physically disconnect the robot command path.

## 1. Connect and configure ROS

From your workstation, choose the connection you are using.

```bash
ssh unitree@172.16.9.203  # wireless
ssh unitree@192.168.123.18  # wired
```

The wireless setup used the Go2’s USB Wi-Fi adapter on AUT-G1. The wired setup used `192.168.123.100/24` on the workstation’s Ethernet interface.

Run these setup commands in every SSH terminal you use for ROS. The Go2 RViz setup used CycloneDDS with `ROS_DOMAIN_ID=0` and `ROS_LOCALHOST_ONLY=0`.

```bash
cd /home/unitree/go2_slam_ws
source /opt/ros/foxy/setup.bash
source ./setup_env.sh
# For AMCL and Nav2:
source /home/unitree/go2_nav2_ws/install/setup.bash
ros2 pkg prefix nav2_bringup
```

Keep the SDK worker in its separate environment.

For isolated replay from the consolidated checkout, use its ROS helper:

```bash
export REPO="$PWD"
# If you built the checkout's Nav2 overlay:
export GO2_NAV_OVERLAY="$REPO/navigation/nav2/install/local_setup.bash"
source "$REPO/setup/navigation/setup_env.sh"
ros2 topic list -t
```

Keep the deployed `CYCLONEDDS_URI`. The RViz test on the Go2 used `~/unitree_ros2/cyclonedds_ws/src/cyclonedds.xml`.

For isolated replay, disconnect the robot network, use fresh shells, unset `CYCLONEDDS_URI`, and set `ROS_LOCALHOST_ONLY=1` and a shared test `ROS_DOMAIN_ID`.

## 2. Start timestamp synchronisation

On the Go2, run `cd /home/unitree/go2_slam_ws` and `python3 time_sync_bridge.py`. For replay from the consolidated checkout, run:

```bash
python3 "$REPO/navigation/slam/scripts/time_sync_bridge.py"
```

In a separate ROS shell, check for `/odom_synced` and a single `odom → base_link` broadcaster. The source odometry must use frames `odom` and `base_link`.

```bash
ros2 topic echo /odom_synced
ros2 run tf2_ros tf2_echo odom base_link
```

## 3. Provide LaserScan input

Choose the profile that matches the scan pipeline. Run one converter per output topic.

| Profile | Scan path | Configuration |
| --- | --- | --- |
| Raw cloud | `/utlidar/cloud_base → /scan → /scan_synced`. The bridge corrects the scan stamp. | `go2_mapping.yaml` and `go2_nav2.yaml` |
| Corrected deskewed cloud | `/cloud_deskewed_synced → /scan_deskewed_test`. The converter projects into `base_link` after timestamp correction. | `go2_mapping_deskewed.yaml` and `go2_nav2_deskewed.yaml` on the Go2 |

These settings were used for the raw and deskewed scan tests on the Go2. Check the output frame, timestamps and wall alignment in RViz before mapping.

```bash
# Raw-cloud profile
ros2 run pointcloud_to_laserscan pointcloud_to_laserscan_node --ros-args \
  -r cloud_in:=/utlidar/cloud_base -r scan:=/scan \
  -p min_height:=-0.25 -p max_height:=0.50 \
  -p angle_min:=-3.14159 -p angle_max:=3.14159 -p angle_increment:=0.0349 \
  -p range_min:=0.35 -p range_max:=8.0
```

```bash
# Deskewed test profile
ros2 run pointcloud_to_laserscan pointcloud_to_laserscan_node --ros-args \
  -r cloud_in:=/cloud_deskewed_synced -r scan:=/scan_deskewed_test \
  -p target_frame:=base_link -p transform_tolerance:=0.05 \
  -p min_height:=-0.10 -p max_height:=0.35 \
  -p angle_min:=-3.14159 -p angle_max:=3.14159 -p angle_increment:=0.01745 \
  -p range_min:=0.20 -p range_max:=10.0
```

## 4. Perform SLAM mapping

Stop other `map → odom` broadcasters. Launch mapping and view `/map` in RViz using fixed frame `map`.

```bash
ros2 launch slam_toolbox online_async_launch.py \
  use_sim_time:=false params_file:=/home/unitree/go2_slam_ws/config/go2_mapping.yaml
```

For `/scan_deskewed_test`, select the Go2’s `config/go2_mapping_deskewed.yaml`. For checkout replay with `/scan_synced`, use `$REPO/navigation/slam/config/go2_mapping.yaml`.

## 5. Save an occupancy map

```bash
mkdir -p /home/unitree/go2_slam_ws/maps
ros2 run nav2_map_server map_saver_cli -t /map --fmt pgm \
  -f /home/unitree/go2_slam_ws/maps/inspection
```

For replay from the checkout, save under `$REPO/navigation/local/maps/`.

Keep the YAML and PGM together. Use the relative PGM filename in the YAML `image` field. If saving a SLAM Toolbox pose graph too, keep its `.posegraph` and `.data` files together.

## 6. Select an existing map

Stop SLAM and choose a map that matches the sensor data. The deskewed AMCL test used `maps/wireless_test_v2.yaml` and `config/go2_nav2_deskewed.yaml` under `/home/unitree/go2_slam_ws`. Set `MAP_YAML` and `NAV_PARAMS` in each launch shell.

For replay from the checkout, the local Nav2 parameter copy below points AMCL at the corrected scan. For a file-load check, use `navigation/slam/maps/synthetic_room.yaml`.

```bash
export MAP_YAML="$REPO/navigation/local/maps/inspection.yaml"
mkdir -p "$REPO/navigation/local"
export NAV_PARAMS="$REPO/navigation/local/go2_nav2_synced.yaml"
sed -E 's|^([[:space:]]*scan_topic:) scan[[:space:]]*$|\1 /scan_synced|' \
  "$REPO/navigation/nav2/config/go2_nav2.yaml" > "$NAV_PARAMS"
```

## 7. Start AMCL and the map server

```bash
ros2 launch nav2_bringup localization_launch.py use_sim_time:=false autostart:=true \
  map:="$MAP_YAML" params_file:="$NAV_PARAMS"
```

Check that `/map_server` and `/amcl` are active. View `/map` in RViz. Check `ros2 param get /amcl scan_topic` and the TF for `base_frame_id`. The saved deskewed YAML points its costmaps at `/scan_deskewed_test`, while its AMCL scan setting is `scan`. Confirm the deployed AMCL subscription or use a local parameter copy with the corrected topic.

## 8. Initialise and monitor localisation

In RViz, use **2D Pose Estimate** at a known map pose. Use the deployed AMCL monitor on the Go2 or inspect the topic and TF directly.

```bash
ros2 topic echo /amcl_pose
ros2 run tf2_ros tf2_echo map base_link
```

Check pose age, alignment and covariance entries 0, 7 and 35 for x, y and yaw. With the Go2 stationary, request an AMCL update with `ros2 service call /request_nomotion_update std_srvs/srv/Empty '{}'`. Keep the deployed freshness and uncertainty limits.

## 9. Start Nav2 and test planning

Start Nav2 on the isolated test graph. Check both costmaps in RViz and pick a free goal in the map.

```bash
# Set NAV_PARAMS to the file selected in step 6 in this shell.
ros2 launch nav2_bringup navigation_launch.py use_sim_time:=false autostart:=true \
  map_subscribe_transient_local:=true params_file:="$NAV_PARAMS"
```

Send a planner-only goal from another configured shell. Replace the example coordinates with the test goal.

```bash
ros2 action send_goal /compute_path_to_pose nav2_msgs/action/ComputePathToPose \
  '{pose: {header: {frame_id: map}, pose: {position: {x: 1.0, y: 1.0}, orientation: {w: 1.0}}}, planner_id: GridBased}'
```

## 10. Test non-actuating Nav2 commands

Keep the robot command path disconnected. On the Go2, `config/nav2_dry_run.launch.py` remaps `/cmd_vel` to `/nav2_test_vel`. Run `ros2 topic info /nav2_test_vel -v` to see which nodes send and receive commands. On an isolated replay with the standard checkout launch, check `/cmd_vel`. Send a **Nav2 Goal** on the isolated graph and observe the active command topic.

## 11. Verify override and cancellation

Run the Go2’s movement bridge, SDK worker and monitors in dry run. Physically prevent the robot from moving. Verify that controller override stops command forwarding, cancels the Nav2 goal and requires an explicit restart. [Dry-run checks](project_handover.md#navigation-movement-handoff)

## 12. Prepare for supervised movement

Complete the dry-run checks, then test the independent physical stop and confirm that the controller can take over. Keep the existing motion limits and stick to the agreed test conditions.

## D1 and thermal inspection

1. On the Go2, use `/home/unitree/D1_arm_recordnreplay`. Check camera retention and clearance, then verify D1 feedback. [Hardware](hardware_requirements.md#d1-and-camera-setup) · [Arm controls](../arm_control/README.md#execution-and-keyboard-commands)
2. Align the clocks. Start the UTi260E’s onboard timelapse at 10 seconds and run the arm’s `i` sequence. Its 20-second pose holds typically yield about two frames per pose. Check the count before leaving the inspection point.
3. On the local PC, put the original JPGs and the Go2 controller’s `pose_log.csv` in `thermal_processing/inputs/<inspection>/`. Preserve the JPG modification times and process the inspection on the PC. [Processing](../thermal_processing/README.md#process-and-visualise)
