# Operating guide

Use the Go2 for sensor checks. Run planner and controller tests with replay or simulation on an isolated ROS graph and physically disconnect the robot command path.

## 1. Connect and configure ROS

From your workstation, choose the connection you are using.

```bash
ssh unitree@172.16.9.203  # wireless
ssh unitree@192.168.123.18  # wired
```

After SSH, run `cd /home/unitree/go2_slam_ws` for navigation. The Go2 already has Unitree SDK2, the deployed DDS configuration and Python scripts. In each ROS shell, use the robot’s existing ROS/DDS setup and `ROS_DOMAIN_ID`. Launch the SDK worker in a separate shell and environment.

For isolated replay from the consolidated checkout, use its ROS helper:

```bash
export REPO="$PWD"
# If you built the checkout's Nav2 overlay:
export GO2_NAV_OVERLAY="$REPO/navigation/nav2/install/local_setup.bash"
source "$REPO/setup/navigation/setup_env.sh"
ros2 topic list -t
```

Set `CYCLONEDDS_URI` to the deployed DDS profile if the robot’s setup script has not set it. The checkout also includes `setup/navigation/cyclonedds_eth.xml` for `eth0`. Match the profile to the Go2’s DDS interface. The connection used for SSH is a separate choice.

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

Use an existing raw `/scan`. If needed, run the Go2’s converter configuration. For replay, this example converts the raw cloud so the bridge corrects its timestamps once. [Converter parameters](https://github.com/ros-perception/pointcloud_to_laserscan/tree/2.0.1)

```bash
ros2 run pointcloud_to_laserscan pointcloud_to_laserscan_node --ros-args \
  -r cloud_in:=/utlidar/cloud_deskewed -r scan:=/scan
ros2 topic echo /scan_synced --qos-profile sensor_data
```

Run the observer in a second shell. Check scan stamps, frame, sensor TF and wall alignment in RViz.

## 4. Perform SLAM mapping

Stop other `map → odom` broadcasters. Launch mapping and view `/map` in RViz using fixed frame `map`.

```bash
ros2 launch slam_toolbox online_async_launch.py \
  use_sim_time:=false params_file:=/home/unitree/go2_slam_ws/config/go2_mapping.yaml
```

For replay from the checkout, use `$REPO/navigation/slam/config/go2_mapping.yaml`.

## 5. Save an occupancy map

```bash
mkdir -p /home/unitree/go2_slam_ws/maps
ros2 run nav2_map_server map_saver_cli -t /map --fmt pgm \
  -f /home/unitree/go2_slam_ws/maps/inspection
```

For replay from the checkout, save under `$REPO/navigation/local/maps/`.

Keep the YAML and PGM together. Use the relative PGM filename in the YAML `image` field. If saving a SLAM Toolbox pose graph too, keep its `.posegraph` and `.data` files together.

## 6. Select an existing map

Stop SLAM and choose a map that matches the sensor data. On the Go2, use the map in `/home/unitree/go2_slam_ws/maps/` and the deployed Nav2 parameter file. Set `MAP_YAML` and `NAV_PARAMS` in the launch shells.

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

Check that `/map_server` and `/amcl` are active. View `/map` in RViz.

## 8. Initialise and monitor localisation

In RViz, use **2D Pose Estimate** at a known map pose. Use the deployed AMCL monitor on the Go2 or inspect the topic and TF directly.

```bash
ros2 topic echo /amcl_pose
ros2 run tf2_ros tf2_echo map base_link
```

Check pose age, alignment and covariance entries 0, 7 and 35 for x, y and yaw. Apply the deployed freshness and uncertainty limits.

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

With the robot command path still disconnected, run `ros2 topic info /cmd_vel -v` and `ros2 topic echo /cmd_vel`. In RViz, send a **Nav2 Goal** on the isolated graph and watch for controller output.

## 11. Verify override and cancellation

Use the Go2’s deployed movement bridge, SDK worker and monitors in dry run with motion independently inhibited. Verify that controller override stops command forwarding, cancels the Nav2 goal and requires an explicit restart. [Dry-run checks](project_handover.md#navigation-movement-handoff)

## 12. Prepare for supervised movement

Pass the dry-run checks and independently validate physical stopping and controller takeover. Keep the deployed motion limits and follow the project owner’s test boundaries.

## D1 and thermal inspection

1. On the Go2, use `/home/unitree/D1_arm_recordnreplay`. Check camera retention and clearance, then verify D1 feedback. [Hardware](hardware_requirements.md#d1-and-camera-setup) · [Arm controls](../arm_control/README.md#execution-and-keyboard-commands)
2. Align the clocks. Start the camera timelapse and use the arm’s `i` sequence to log pose windows.
3. On the local PC, put the original JPGs and the Go2 controller’s `pose_log.csv` in `thermal_processing/inputs/<inspection>/`. Preserve the JPG modification times and process the inspection on the PC. [Processing](../thermal_processing/README.md#process-and-visualise)
