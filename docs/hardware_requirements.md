# Hardware requirements

| Hardware | Use |
| --- | --- |
| Unitree Go2 Edu and controller | Onboard LiDAR, odometry and controller takeover. [SSH commands](operating_guide.md#1-connect-and-configure-ros) |
| Jetson Orin Nano | Ubuntu 20.04 and ROS 2 Foxy navigation. Use the deployed Go2 SDK and DDS settings. |
| Unitree D1 | Camera positioning with the approved power, data and mounting hardware. |
| UNI-T UTi260E | Original radiometric JPGs, optionally captured in timelapse mode. |
| Analysis workstation | Thermal CLI and dashboard, with storage for captures and pose logs. |

## D1 and camera setup

Use the approved bracket and cable routing. Verify payload limits, retention and clearance at Home, Low, Mid, High and wrist swivel positions. Support the arm if torque is released and confirm the independent stop procedure before operating it.

Align the camera and arm host clocks. For comparable runs, record camera aim, distance and emissivity settings. Keep the matching `pose_log.csv` with each capture set.
