# Project handover

## Implementation and evidence

| Component | Status |
| --- | --- |
| Navigation | Prior demonstrations covered mapping, map loading, AMCL, costmaps, planning, velocity commands, dry-run override and goal cancellation. Physical stopping, takeover and end-to-end motion remain unverified in this handover. |
| D1 arm | The 6 November notes record a timed inspection test. A second D1 was steadier at High in the October comparison. Confirm stability with the current camera mount and load. |
| Thermal | The 6 November notes report consistent repeated captures at one spot. The CLI, dashboard and repeatability tool also passed offline checks. [Validation report](validation_report.md) |

## Take over the working environment

Connect using the [Go2 SSH commands](operating_guide.md#1-connect-and-configure-ros). Keep navigation in `/home/unitree/go2_slam_ws` and arm control in `/home/unitree/D1_arm_recordnreplay`. Reuse the deployed SDK2, DDS profile and Python scripts. Transfer the camera JPGs and the arm’s `pose_log.csv` to the local PC for [thermal processing](../thermal_processing/README.md#process-and-visualise).

## Navigation movement handoff

Keep ROS and Unitree SDK2 in separate processes. Use the robot’s deployed baseline, keep experimental profiles separate, and record these checks with motion independently inhibited:

| Guard | Evidence to capture |
| --- | --- |
| Dry run and motion bounds | Dry run is the default. Confirm linear and angular limits and maximum move duration. |
| Controller override | Forwarding stops and Nav2 cancels the active goal. Returning the controller to neutral leaves the session stopped. |
| Worker and velocity watchdogs | Independently pause the SDK heartbeat and velocity input. Confirm the stop response in each case. |
| LaserScan and AMCL | Confirm stale scan, stale pose and excessive pose uncertainty each stop or inhibit forwarding. |
| Restart | Clear each fault and confirm the session requires an explicit restart. |

Validate independent physical stopping and controller takeover before supervised movement.
