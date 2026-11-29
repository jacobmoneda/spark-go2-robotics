# Known limitations

## Navigation

- The backup has no `nav2_movement_bridge.py`, `sdk_remote_worker.py`, `remote_monitor.py` or `amcl_monitor.py`. The original ROS and SDK environments, controller input transport, exact safeguard thresholds and launch flags are unavailable. Nav2 controller limits in the YAML are separate from movement bridge safety limits.
- Historical results include SLAM map saving/loading, AMCL, costmaps, planning, velocity generation, inter-process communication, dry-run controller override and goal cancellation. Duplicated/distorted walls, AMCL covariance and freshness, and intermittent navigation command reception remained outstanding. See the [handover evidence](project_handover.md#implementation-and-evidence).
- The timestamp bridge uses a shared one-time offset. It assumes that the three inputs share a clock and that the clock stays stable throughout the run. Sensor time reset, stale data and competing TF publishers can disrupt the result.
- The raw-scan converter example and synchronised AMCL parameter adjustment come from interface inspection. The original converter configuration and calibrated sensor TF must be recovered for robot-side use.
- The representative project occupancy maps and pose graphs remain in the backups. The shipped synthetic map verifies file layout and loading with a compatible stack. It represents a fictional room and has no bundled sensor replay.
- Independent physical stopping, controller takeover, safe restart and end-to-end autonomous movement have no verification evidence in the provided backup.

## D1 arm

- The active High preset and the earlier commented wrist pose are distinguishable in source history. Physical accuracy with the camera mount and full load is unverified here.
- The controller caches feedback without a freshness watchdog. Its command loop is blocked during pose waits and the timed sequence, so keyboard hold, torque disable and quit may be delayed. Quitting only exits the process. Torque disable releases load support. The feedback callback writes the readiness flag under a mutex while `WaitForPose` reads that flag outside the mutex. Review that race before increasing the operational scope.
- `WaitForPose` times out, and the timed sequence can continue and log an acquisition interval. A logged label needs corroboration from feedback and the images.
- Replay uses fixed 100 ms spacing and consumes joint values rather than timestamps. It has no listed collision planning, trajectory certification or online stop gate. The teaching recorder’s rate comes from incoming feedback.
- Runtime DDS compatibility, firmware support, stop procedures and camera retention need verification on the intended Linux deployment and hardware. The command-line interface does not choose a network adapter.

## Thermal

- Extraction assumes the UTi260E JPG layout used by the backup. It takes a big-endian float from each eight-byte record after the final JPEG marker and four extra bytes. Other camera formats, altered JPGs and firmware variations can fail or decode incorrectly.
- The processor reads camera-reported temperatures. Their accuracy depends on camera settings, calibration, emissivity, reflections, environmental conditions and viewing geometry. This repository contains no independent temperature reference or metrology procedure. Colours are for display.
- Frame-to-pose matching uses timestamp windows and assumes aligned local clocks and preserved file modification times. No EXIF-based synchronisation or clock drift correction is implemented.
- The dashboard and repeatability utility analyse image-space data. Changes in camera pose or scene can appear as temperature differences. No 3D registration, LiDAR digital twin or calibrated RGB-to-thermal alignment is included.
