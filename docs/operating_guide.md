# Operating guide

Follow steps 1–3 for sensor bringup, 4–5 for mapping, 6–9 for AMCL and planning, and 10 for isolated velocity command inspection. Steps 11–12 describe the separate movement integration gate. A robot-facing ROS shell can perform sensor diagnostics. Run planner and controller action tests only on an isolated ROS graph with approved replay or simulation data and with the robot command path physically disconnected.

## 1. Connect and configure ROS

Obtain the approved account and host information for the Go2 or its Jetson from the project owner. Check the SSH host key against the deployment record during the first connection. Use the absolute location of the installed repository for `GO2_REPO`.

```bash
ssh "$GO2_SSH_USER@$GO2_SSH_HOST"
cd "$GO2_REPO"
export REPO="$PWD"
ip -br addr
```

In every new Jetson ROS shell, set the deployment's confirmed `ROS_DOMAIN_ID`, select the approved robot-facing CycloneDDS configuration, then source Foxy and the overlay. If the original config is unavailable, copy the example to an ignored local file, replace `REPLACE_WITH_INTERFACE` with the actual interface name, and review DDS discovery settings with the deployment owner before use.

```bash
mkdir -p navigation/local/maps
# Initial copy only. Edit this local file before exporting it.
cp -n setup/navigation/cyclonedds_eth.xml.example navigation/local/cyclonedds_eth.xml
export CYCLONEDDS_URI="file://$REPO/navigation/local/cyclonedds_eth.xml"
export GO2_NAV_OVERLAY="$REPO/navigation/nav2/install/local_setup.bash"
source "$REPO/setup/navigation/setup_env.sh"
ros2 topic list -t
```

For replay or simulation on a standalone Foxy host, disconnect the robot network and start fresh ROS shells. Use `unset CYCLONEDDS_URI`, `export ROS_LOCALHOST_ONLY=1` and the same dedicated test `ROS_DOMAIN_ID` throughout the bench session. Source the setup helper again on that host. Keep the SDK environment separate. A ROS domain or localhost setting alone cannot verify a physical inhibit.

## 2. Start timestamp synchronisation

```bash
python3 "$REPO/navigation/slam/scripts/time_sync_bridge.py"
```

In a separate configured terminal:

```bash
ros2 topic info /utlidar/robot_odom -v
ros2 topic echo /odom_synced
ros2 run tf2_ros tf2_echo odom base_link
```

The first valid odometry message must have `odom` and `base_link` frames. The node computes a single offset from that message, then publishes corrected odometry and matching TF. Check for duplicate `odom → base_link` publishers. With recordings, use the same ROS clock strategy across the replay and ROS nodes. The bridge commands here use wall time and apply the offset at start.

## 3. Provide LaserScan input

If the robot or recording already has a valid raw `/scan`, use it as the bridge input. Otherwise, check that `/utlidar/cloud_deskewed` has the expected raw timestamp and frame and that TF can connect that sensor frame to `base_link` at the corrected time. Run the Foxy converter in another terminal. This is a reconstructed example because the original converter arguments and calibrated filter parameters were absent.

```bash
ros2 run pointcloud_to_laserscan pointcloud_to_laserscan_node --ros-args \
  -r cloud_in:=/utlidar/cloud_deskewed -r scan:=/scan
```

This route keeps the converter in the input frame and applies the time offset once, in the bridge. Confirm the cloud is suitable for projecting a planar scan and supply the approved conversion parameters for that sensor frame as needed. The converter may wait for a scan subscriber before consuming cloud messages. Avoid connecting a scan made from `/cloud_deskewed_synced` back to `/scan`, which would correct the same stamp twice. [Converter inputs, outputs and parameters](https://github.com/ros-perception/pointcloud_to_laserscan/tree/2.0.1#ros-2-pointcloud---laserscan-converters)

```bash
ros2 topic hz /scan_synced
ros2 topic echo /scan_synced --qos-profile sensor_data
```

Inspect the header frame, time, ranges, direction and visible obstacles in RViz. Confirm the sensor transform comes from the project’s calibrated TF. If the cloud is already in a world or odometry frame, use the recovered site converter profile and check the resulting scan in replay before mapping.

## 4. Perform SLAM mapping

Ensure AMCL and any other `map → odom` broadcaster are stopped. Launch the mapper and display `/map` in RViz with fixed frame `map`. Use an approved replay or simulation for non-actuating validation. Check closure and consistency against known walls before saving. [SLAM Toolbox Foxy launch](https://github.com/SteveMacenski/slam_toolbox/blob/foxy-devel/launch/online_async_launch.py)

```bash
ros2 launch slam_toolbox online_async_launch.py \
  use_sim_time:=false params_file:="$REPO/navigation/slam/config/go2_mapping.yaml"
```

## 5. Save an occupancy map

With the mapping session active, save the occupancy raster and YAML to local storage, then inspect the pair. In the YAML, set `image` to the colocated PGM filename if the saver wrote an absolute path. If the map saver misses an existing map, check `/map` publisher QoS and whether the map is updating. [Foxy map saver command options](https://raw.githubusercontent.com/ros-navigation/navigation2/0.4.7/nav2_map_server/src/map_saver/main_cli.cpp)

```bash
mkdir -p "$REPO/navigation/local/maps"
ros2 run nav2_map_server map_saver_cli -t /map --fmt pgm \
  -f "$REPO/navigation/local/maps/inspection"
```

Retain serialized graphs through SLAM Toolbox separately if graph replay or continued mapping is needed. Keep `.posegraph` and `.data` together. AMCL uses the occupancy YAML and raster.

## 6. Select an existing map

Stop mapping and confirm that the map's YAML and image describe the test environment used by the sensor data. Use the synthetic room pair for a map-load smoke check. It requires matching simulated sensor data to test localisation or planning.

```bash
export MAP_YAML="$REPO/navigation/local/maps/inspection.yaml"
# For a map-load-only smoke check:
# export MAP_YAML="$REPO/navigation/slam/maps/synthetic_room.yaml"
test -r "$MAP_YAML"

# Configure AMCL to consume the corrected scan, keeping the original YAML intact.
mkdir -p "$REPO/navigation/local"
export NAV_PARAMS="$REPO/navigation/local/go2_nav2_synced.yaml"
sed -E 's|^([[:space:]]*scan_topic:) scan[[:space:]]*$|\1 /scan_synced|' \
  "$REPO/navigation/nav2/config/go2_nav2.yaml" > "$NAV_PARAMS"
grep 'scan_topic: /scan_synced' "$NAV_PARAMS"
```

## 7. Start AMCL and the map server

```bash
ros2 launch nav2_bringup localization_launch.py use_sim_time:=false autostart:=true \
  map:="$MAP_YAML" params_file:="$NAV_PARAMS"
```

Observe `/map` in RViz. Check both nodes are active with `ros2 lifecycle get /map_server` and `ros2 lifecycle get /amcl`. The launch rewrite sets the map file from `map:=`, replacing the TurtleBot3 map placeholder in the original YAML. `map → odom` should come from AMCL once it has a valid pose.

## 8. Initialise and monitor localisation

In RViz with fixed frame `map`, use **2D Pose Estimate** to publish `/initialpose` at a known map location and orientation. Use approved replay data showing changes in pose where needed. Inspect alignment and uncertainty before planning.

```bash
ros2 topic echo /amcl_pose
ros2 topic hz /amcl_pose
ros2 run tf2_ros tf2_echo map base_link
```

Compare the pose stamp with the current ROS clock and inspect covariance entries 0, 7 and 35 for x, y and yaw. Look for meaningful changes and sustained alignment in RViz. AMCL can update infrequently with a stationary platform. A stale or unstable pose remains a blocker for movement validation. Use the project’s actual validated acceptance limits after recovering the missing monitor and bridge.

## 9. Start Nav2 and test planning

With localisation running and the graph isolated from actuators, start navigation from another overlay shell. Enable transient-local map delivery so the static layer can receive the already available map. Inspect global and local costmaps in RViz.

```bash
export NAV_PARAMS="$REPO/navigation/local/go2_nav2_synced.yaml"
ros2 launch nav2_bringup navigation_launch.py use_sim_time:=false autostart:=true \
  map_subscribe_transient_local:=true params_file:="$NAV_PARAMS"
```

Use the planner-only action first. Replace the example coordinates and orientation with a free goal in the applicable map. Look for a returned path and inspect it against obstacles.

```bash
ros2 action list -t
ros2 action send_goal /compute_path_to_pose nav2_msgs/action/ComputePathToPose \
  '{pose: {header: {frame_id: map}, pose: {position: {x: 1.0, y: 1.0}, orientation: {w: 1.0}}}, planner_id: GridBased}'
```

## 10. Test non-actuating Nav2 commands

Preserve the physical disconnection and check `/cmd_vel` subscriptions before sending a goal. In one terminal observe the ROS command stream and its rate. Controller output can be intermittent if transformations, localisation or costmaps are unavailable.

```bash
ros2 topic info /cmd_vel -v
ros2 topic echo /cmd_vel
# In another terminal, if needed: ros2 topic hz /cmd_vel
```

In another configured terminal use RViz **Nav2 Goal** or the action below, replacing the example coordinates as above. Observe the command stream without any SDK consumer linked to an actuator.

```bash
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose \
  '{pose: {header: {frame_id: map}, pose: {position: {x: 1.0, y: 1.0}, orientation: {w: 1.0}}}}' \
  --feedback
```

This test validates ROS command generation. The original movement bridge’s dry-run behaviour requires the missing source. [Foxy action definitions](https://github.com/ros-navigation/navigation2/tree/0.4.7/nav2_msgs/action)

## 11. Verify override and cancellation after recovery

Obtain the working movement source and launch procedure in the [handoff](project_handover.md#navigation-movement-handoff) before attempting the bridge dry run. Recreate the original ROS and SDK process separation, verify that dry run is the default, and set up inputs with physical motion independently inhibited. Start a Nav2 goal, use the expected controller override input, and record the controller event, bridge stop, cessation of forwarded commands and Nav2 goal cancellation status. Confirm that clearing the input does not resume movement and that explicit restart is required. Exercise each watchdog and LaserScan/AMCL gate individually through the proven test harness. The supplied checkout cannot perform these checks end to end.

## 12. Prepare for any later supervised movement

Movement remains gated on restoring and reviewing both processes, passing the [handoff checks](project_handover.md#navigation-movement-handoff), independently validating physical stop and controller takeover, and recording approval and test boundaries with the project owner. Use the preserved, validated limits for any later test. The offline controller observation in step 10 does not establish that movement is ready.

## D1 and thermal inspection

1. Build the D1 tools, prepare the work area and verify camera retention and clearance using the [hardware guide](hardware_requirements.md#d1-and-camera-setup). Use the approved independent physical stop and supervision arrangements. Start with feedback, then use the [arm controller](../arm_control/README.md#execution-and-keyboard-commands) only when the area and setup have been checked.
2. Check camera and arm host clocks. Start the UTi260E timelapse on the camera. Keep captures and `pose_log.csv` together. The arm controller’s `i` sequence logs the timed windows while the camera captures independently. Observe pose achievement and check the windows against actual captures.
3. Transfer the original files with modification times preserved into `thermal_processing/inputs/<inspection>/`. Run the [thermal workflow](../thermal_processing/README.md#process-and-visualise). Inspect extraction status, pose labels, and repeatability across frames before relying on a comparison.
