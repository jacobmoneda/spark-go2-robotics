# Project handover

## Implementation and test results

| Component | Status |
| --- | --- |
| Navigation | Go2 tests covered mapping, loading a saved map, AMCL, costmaps, path planning and velocity commands. Dry-run tests covered controller override and goal cancellation. Physical stopping, controller takeover and end-to-end motion still need verification. |
| D1 arm | The timed inspection ran on 6 November. In the October comparison, the second D1 held the High pose more steadily. Confirm stability with the current camera mount and load. |
| Thermal | Repeated captures at the same spot gave consistent results on 6 November. The CLI, dashboard and repeatability tool also passed offline checks. |

## Deployment setup

Connect using the [Go2 SSH commands](operating_guide.md#1-connect-and-configure-ros). Keep navigation in `/home/unitree/go2_slam_ws` and arm control in `/home/unitree/D1_arm_recordnreplay`. Use the SDK2, DDS settings and Python scripts already on the Go2. Transfer the camera JPGs and the arm’s `pose_log.csv` to the local PC for [thermal processing](../thermal_processing/README.md#process-and-visualise).

## Navigation movement handoff

Keep ROS and Unitree SDK2 in separate processes. Use the Go2’s current settings and keep experimental profiles separate. Run these checks in dry run with the robot physically prevented from moving, and record the results.

| Check | What to verify |
| --- | --- |
| Dry run and motion bounds | Dry run is the default. Confirm linear and angular limits and maximum move duration. |
| Controller override | Forwarding stops and Nav2 cancels the active goal. Returning the controller to neutral leaves the session stopped. |
| Worker and velocity watchdogs | Independently pause the SDK heartbeat and velocity input. Confirm the stop response in each case. |
| LaserScan and AMCL | Confirm stale scan, stale pose and excessive pose uncertainty each stop or inhibit forwarding. |
| Restart | Clear each fault and confirm the session requires an explicit restart. |

Test the independent physical stop and confirm that the controller can take over before supervised movement.
