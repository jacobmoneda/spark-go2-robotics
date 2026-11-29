# Project handover

## Implementation and evidence

| Component | What was implemented | What the evidence supports |
| --- | --- | --- |
| Mapping and localisation | Timestamp correction, odometry TF, SLAM Toolbox configurations, saved map pairs, Nav2 map server and AMCL. | The brief reports completed mapping, saving/loading and AMCL operation. The original directories contain occupancy maps and pose graph artefacts. The backup has no live-session trace proving mapping quality or low uncertainty. |
| ROS navigation | Local and global costmaps, Nav2 planner/controller configuration, Foxy launch overlay. | The brief reports costmap operation, a global path and local velocity generation. ROS runtime could not be repeated on the handover host. |
| Movement integration | A ROS-to-SDK process split, dry run, operator-input detection, override and Nav2 goal cancellation are reported. | These are prior demonstrations described in the brief. Missing source and operating logs prevent independent review or a repeat dry run. Physical stop/takeover and end-to-end autonomy remain open. |
| D1 | Current keyboard inspection controller, camera gripper handling, timed Low/Mid/High intervals and teaching/replay tools. | Local history identifies the latest active High-pose revision (`6ece789`) and earlier inspection/gripper/pose-logging work. Pose logs in the thermal inputs show timed collection was used. The supplied CMake cache records a failed Windows compiler discovery. It does not establish the SDK build or a hardware test. |
| Thermal | UTi260E pixel extraction, RGB extraction, per-frame and per-inspection CSVs, dashboard and optional repeatability tool. | The backup has prior generated CSVs, heatmaps and repeatability outputs. See the [validation report](validation_report.md) for the repeated offline checks and their scope. |

## Take over the working environment

1. Identify the approved Go2 Edu, Jetson Orin Nano, D1, camera, controller and mounting hardware with the project owner. Recover the exact robot image, ROS/DDS settings, SDK revisions, site network settings and calibration record. Use the [hardware guide](hardware_requirements.md) and [installation guide](installation_guide.md).
2. Reproduce the thermal flow with the fixture before processing approved captures. On Foxy, build the Nav2 overlay and follow the [operating guide](operating_guide.md) to check the timestamp, map, localisation and planner chain on replay or simulation. Record software versions and keep the module workflows independent.
3. Resolve the missing movement source and validate its guards. Build the D1 module on the matching SDK image and verify feedback, reach, independent stop and camera retention under the owner’s controlled test procedure. Review the D1 stop responsiveness and timeout logging before relying on unattended sequences.
4. Confirm the project’s map and dataset release permissions and choose a representative authorised replay and camera capture for regression testing. Revisit map geometry and AMCL stability before proposing automation across navigation, arm and camera. The integration point available now is the `pose_log.csv` transfer.

## Navigation movement handoff

Retrieve the exact working copy from the robot, Jetson, another authorised backup or the original developer. Include `nav2_movement_bridge.py`, `sdk_remote_worker.py`, `remote_monitor.py`, `amcl_monitor.py`, original `setup_env.sh` and `cyclonedds_eth.xml`, unit or launch scripts, IPC contract, configured controller interface and dependency versions. Obtain the actual PointCloud-to-LaserScan parameters, LiDAR TF, and the baseline and any experimental/relaxed configs along with the test logs. The supplied stand-ins are limited to ROS setup and diagnostics.

Before including or running the recovered movement code, trace the original configuration references, confirm no live-motion settings are enabled by default, and document which launch path was used in the successful prior dry-run. Keep experimental configuration opt-in and documented separately. Preserve the process split. Verify all of these with motion independently inhibited and retain timestamped evidence:

| Guard | Dry-run evidence to capture |
| --- | --- |
| Mode and motion bounds | Default dry run gates SDK actuation. Requested linear and angular speeds are limited by the recovered baseline. The maximum movement duration expires and commands stop. |
| Controller override | Physical or harnessed controller input is seen by the expected process, forwarding stops, the active Nav2 goal is cancelled, and neutral input does not resume the stopped session. |
| SDK worker and velocity watchdogs | Stopping the worker heartbeat or pausing incoming velocity commands independently produces the documented stop response. |
| LaserScan freshness | Missing or stale scan data produces the documented stop or inhibit. |
| AMCL freshness and uncertainty | Missing, stale or uncertain localisation produces the documented stop or inhibit, with original thresholds preserved. |
| Restart | Clear the fault, confirm outputs stay stopped, and verify the original explicit restart procedure. |

Once the software checks pass, the project owner must arrange independent physical stop and controller takeover validation before any supervised base-motion test. Record the known limits from the [limitations document](known_limitations.md) alongside any new results. The handover checkout stops at isolated command observation until the missing pieces and evidence are available.
