# Source inventory

| Source | Disposition |
| --- | --- |
| Go2 timestamp bridge, `go2_mapping.yaml` and `go2_nav2.yaml` | Copied into `navigation/`. The runbook creates a local AMCL parameter copy for `/scan_synced`. |
| Nav2 `nav2_bringup` | Preserved as a complete Foxy overlay with launch files, parameters and assets. |
| Go2 SDK2, deployed DDS config and Python scripts | Available on the Go2. Use its movement bridge, SDK worker, monitors and deployed launch settings. The checkout includes a ROS shell helper and `setup/navigation/cyclonedds_eth.xml` for `eth0`. |
| Earlier TF and timestamp bridges, pre-sync and deskewed configs, SLAM Toolbox localisation | Remain in the original Go2 backup. SLAM Toolbox localisation uses a pose graph. The runbook uses AMCL with an occupancy map. |
| Original maps, graph files, camera captures and pose logs | Remain in the backups. The checkout includes a synthetic room and thermal fixture generator. |
| D1 C++ and DDS message sources | The checkout builds `multiple_joint_angle_control` with `ArmString_` and `PubServoInfo_`. Earlier demos, teaching tools and their unused message types remain in commit `46b5d80` and the original backup. |
| Thermal CLI, dashboard and repeatability tool | Preserved at the module root and in `tools/`. The repeatability tool came from thermal commit `f1dd46f`. Console labels use ASCII. |
| Build output, caches and legacy thermal Dev Container | Kept out of the checkout. |
| External LiDAR digital twin | Outside the supplied scope. |

## Licences and confidentiality

The Nav2 overlay retains its copyright notices and [Apache 2.0 licence](../navigation/nav2/src/nav2_bringup/LICENSE). The project has no repository-wide licence. Keep Unitree dependencies under their vendor terms and confirm sharing permissions with AUT and Spark.
