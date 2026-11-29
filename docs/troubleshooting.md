# Troubleshooting

## Navigation

| Symptom | What to check |
| --- | --- |
| No Go2 topics | Check the physical link, `ip -br addr`, `ROS_DOMAIN_ID`, `RMW_IMPLEMENTATION`, `ROS_LOCALHOST_ONLY` and `CYCLONEDDS_URI` in the terminal. Confirm the configured interface and discovery settings with the robot owner. After changing the DDS environment, restart the ROS CLI daemon using `ros2 daemon stop` and `ros2 daemon start`. |
| DDS initialisation fails when another tool starts | Source Foxy in the ROS-only terminal and use the SDK environment separately. Check which Cyclone DDS version each process loads and which config schema it expects. The supplied interface example is for Foxy ROS. |
| Raw data exists but corrected topics are empty | Verify `/utlidar/robot_odom` appears with frame `odom` and child frame `base_link`. The bridge waits for one valid odometry sample. Check sensor QoS with `ros2 topic info /utlidar/robot_odom -v` and try `ros2 topic echo /scan_synced --qos-profile sensor_data`. |
| Converter does not generate a scan | Check the `cloud_in` remap, cloud fields and frame, scan subscriber presence and QoS. Inspect the resulting scan in RViz. Verify any calibrated height, angular and range filters against the robot’s sensor mount. |
| TF lookup errors or time extrapolation | Check `ros2 run tf2_ros tf2_echo odom base_link` and the LiDAR frame chain. Compare stamps in the raw and corrected streams. Use one odometry TF broadcaster and one `map → odom` broadcaster. Check ROS wall/sim time consistency and restart the timestamp bridge for a replay restart or sensor clock reset. |
| Duplicated or distorted walls | Compare the raw and corrected streams and the scan frame. Visually inspect calibration, odometry drift and repeat wall alignment using an approved capture. Record test profiles and map provenance. |
| Map fails to save or load | Check the map topic and QoS, map server lifecycle state, the YAML `image` path, the colocated PGM and file permissions. Use the synthetic fixture to isolate file issues from LiDAR issues. |
| AMCL pose is absent, stale or uncertain | Check active lifecycle state, map and corrected scan subscriptions, `map`, `odom`, `base_link` and sensor TF, correct initial pose and covariance. Inspect the particle cloud and alignment. A stationary robot may produce infrequent updates. Keep freshness and uncertainty gates active. |
| No global path | Check `/compute_path_to_pose`, costmap lifecycle, map QoS, map/goal frame, planner ID `GridBased` and whether the start or goal is in an obstacle or unknown cell. |
| No or intermittent `/cmd_vel` | Check whether `/navigate_to_pose` is accepted, `controller_server` is active, local costmap and odometry are current, and the path is feasible. Inspect action status and controller logs alongside `/cmd_vel`. The original movement bridge, worker and monitors are missing. |

## D1 arm

- If DDS or Unitree headers are missing, match the SDK and Iceoryx installation to the paths in `arm_control/CMakeLists.txt`. Check the SDK’s architecture and C++ ABI, library search path, and the corresponding C and C++ DDS libraries before diagnosing source failures.
- If feedback is empty, check the power/data connection, the DDS interface, domain `0` and `current_servo_angle`. Use `get_arm_joint_angle` for feedback inspection. The controller’s movement and gripper commands rely on that stream.
- If a pose times out, check feedback, joint clearance, target feasibility and camera mounting. Treat any logged capture interval for the timed-out pose as suspect.
- If replay appears empty, check `recorded_angles.csv` in the working directory, its seven values per row and whether recording completed. Recordings are overwritten by the next `record_joint_angles` session in that directory.

## Thermal

- If the thermal payload is missing or too short, check for original radiometric JPGs from the camera. Exported views, screenshots and re-encoded copies often omit embedded data. Inspect each frame’s status in `inspection_summary.csv`.
- For missing RGB output, confirm the source contains the expected second embedded JPEG. Use the thermal views when RGB extraction is unavailable.
- If poses are `UNKNOWN` or incorrect, compare image modification times to paired `START` and `END` rows. Check time zone and clock skew between devices and whether the transfer preserved modification time. Use file names containing `LOW`, `MID` or `HIGH` only where the assignment is independently known.
- If the dashboard reports missing inputs or results, launch from `thermal_processing/`, use `inputs/<inspection>/`, and run the processor or use the dashboard’s processing button. If older CSVs contain paths from another machine, reprocess the approved local inputs.
- If repeatability has no comparisons, the analysis requires repeated valid frames with a shared pose label and comparable scene, viewpoint and settings. Check `inspection_summary.csv` before reading the derived plots.
