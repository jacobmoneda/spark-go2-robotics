# Known limitations

## Navigation

- Open navigation issues include distorted walls, AMCL uncertainty or stale poses, and intermittent velocity commands. [Implementation and test results](project_handover.md#implementation-and-test-results)
- The timestamp bridge uses a shared one-time offset. It assumes that the three inputs share a clock and that the clock stays stable throughout the run. Sensor time reset, stale data and competing TF publishers can disrupt the result.
- Use the Go2’s configured converter and calibrated sensor TF. The synthetic map is a map-loading fixture.
- Independent physical stopping, controller takeover, safe restart and end-to-end autonomous movement still need testing.

## D1 arm

- In the October comparison, the first D1 vibrated in the High pose. The second D1 was steadier. Check repeatability with the fitted arm, camera and load.
- The controller caches feedback without a freshness watchdog. Its command loop is blocked during pose waits and the timed sequence, so keyboard hold, torque disable and quit may be delayed. Quitting only exits the process. Torque disable releases load support. The feedback callback writes the readiness flag under a mutex while `WaitForPose` reads that flag outside the mutex. Review that race before increasing the operational scope.
- `WaitForPose` times out, and the timed sequence can continue and log an acquisition interval. A logged label needs corroboration from feedback and the images.
- Runtime DDS compatibility, firmware support, stop procedures and camera retention need verification on the intended Linux deployment and hardware. The command-line interface does not choose a network adapter.

## Thermal

- The parser expects the original UTi260E JPG format used for the cabinet inspections. It takes a big-endian float from each eight-byte record after the final JPEG marker and four extra bytes. Other camera formats, altered JPGs and firmware variations can fail or decode incorrectly.
- The processor reads camera-reported temperatures. Their accuracy depends on camera settings, calibration, emissivity, reflections, environmental conditions and viewing geometry. Cabinet inspections showed apparent hotspots on low-emissivity metal. Record emissivity and target distance and treat readings as screening data until validated against a reference.
- Frame-to-pose matching uses timestamp windows and assumes aligned local clocks and preserved file modification times. No EXIF-based synchronisation or clock drift correction is implemented.
- The dashboard and repeatability utility analyse image-space data. Changes in camera pose or scene can appear as temperature differences. No 3D registration, LiDAR digital twin or calibrated RGB-to-thermal alignment is included.
