# Known limitations

## Navigation

- Open navigation issues include distorted walls, AMCL uncertainty or stale poses, and intermittent velocity commands. [Handover evidence](project_handover.md#implementation-and-evidence)
- The timestamp bridge uses a shared one-time offset. It assumes that the three inputs share a clock and that the clock stays stable throughout the run. Sensor time reset, stale data and competing TF publishers can disrupt the result.
- Use the Go2’s configured converter and calibrated sensor TF. The synthetic map is a map-loading fixture.
- Independent physical stopping, controller takeover, safe restart and end-to-end autonomous movement have no verification evidence in the provided backup.

## D1 arm

- The original D1 vibrated at High in the research trial. A second D1 was steadier. Check repeatability with the fitted arm, camera and load.
- The controller caches feedback without a freshness watchdog. Its command loop is blocked during pose waits and the timed sequence, so keyboard hold, torque disable and quit may be delayed. Quitting only exits the process. Torque disable releases load support. The feedback callback writes the readiness flag under a mutex while `WaitForPose` reads that flag outside the mutex. Review that race before increasing the operational scope.
- `WaitForPose` times out, and the timed sequence can continue and log an acquisition interval. A logged label needs corroboration from feedback and the images.
- Replay uses fixed 100 ms spacing and consumes joint values rather than timestamps. It has no listed collision planning, trajectory certification or online stop gate. The teaching recorder’s rate comes from incoming feedback.
- Runtime DDS compatibility, firmware support, stop procedures and camera retention need verification on the intended Linux deployment and hardware. The command-line interface does not choose a network adapter.

## Thermal

- Extraction assumes the UTi260E JPG layout used by the backup. It takes a big-endian float from each eight-byte record after the final JPEG marker and four extra bytes. Other camera formats, altered JPGs and firmware variations can fail or decode incorrectly.
- The processor reads camera-reported temperatures. Their accuracy depends on camera settings, calibration, emissivity, reflections, environmental conditions and viewing geometry. The research noted apparent hotspots on low-emissivity metal. Record emissivity and target distance and treat readings as screening data until validated against a reference.
- Frame-to-pose matching uses timestamp windows and assumes aligned local clocks and preserved file modification times. No EXIF-based synchronisation or clock drift correction is implemented.
- The dashboard and repeatability utility analyse image-space data. Changes in camera pose or scene can appear as temperature differences. No 3D registration, LiDAR digital twin or calibrated RGB-to-thermal alignment is included.
