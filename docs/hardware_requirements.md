# Hardware requirements

| Hardware | Role | Handover check |
| --- | --- | --- |
| Unitree Go2 Edu with working onboard LiDAR | Emits LiDAR odometry and deskewed point cloud. Provides the robot base and its physical controller. | Confirm firmware, power, controller pairing and approved network parameters with the robot owner. |
| NVIDIA Jetson Orin Nano with the project image | Runs robot-facing ROS 2 Foxy components. | Confirm Ubuntu 20.04, device name, ROS domain, DDS RMW and the robot-facing interface on the deployed unit. |
| Unitree D1 arm and its approved power/data connection | Holds and positions the camera. | Confirm D1 service availability, supported SDK revision, secure mount, clear working area, and an independent physical stop procedure. |
| UNI-T UTi260E and storage media | Captures original radiometric JPGs, optionally in timelapse mode. | Check format, capture settings, time zone and clock alignment. Keep enough storage for the inspection. |
| Analysis workstation | Runs the thermal CLI and dashboard and can host offline ROS checks. | Python, local storage and an approved way to transfer camera captures and pose logs. |

## D1 and camera setup

Use the project’s existing approved brackets, supported payload and cable routing. Check that the camera and fittings are secure at Home, Low, Mid, High and the wrist orientations. Confirm clearance between the arm, camera, robot body and cabinet, allowing for the full planned travel and any release of torque. A gripper hold command cannot establish that the camera is mechanically secure. Confirm load limits and mounting instructions with the hardware owner before actuating.

Record camera aim, distance, emissivity setting, clock alignment and other capture conditions if the results will be compared across runs. Keep the camera connected to its own storage workflow and transfer the correct pose log with each set of images.

Use network names and addresses from the approved deployment record. `ip -br link` and `ip -br addr` show the available Linux interfaces. Keep local DDS files and any private host or network details under an ignored local directory.
