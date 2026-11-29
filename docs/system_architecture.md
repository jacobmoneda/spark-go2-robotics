# System architecture

## Inspection workflow

```mermaid
flowchart LR
    LiDAR[Go2 LiDAR] --> Nav[Foxy SLAM, AMCL and Nav2]
    Operator[Operator] --> Arm[D1 inspection controller]
    Arm --> Mount[Camera positioning]
    Arm --> Pose[Pose time log]
    Camera[UTi260E camera] --> JPG[Original radiometric JPGs]
    Mount --> Camera
    Pose --> Thermal[Thermal processing]
    JPG --> Thermal
    Thermal --> Report[Dashboard and CSV analysis]
    Nav -. Potential future pose and map registration .-> Thermal
```

The operator transfers the pose log and thermal captures. Arm movement within the timed sequence is implemented. Camera triggering, route-to-inspection coordination and registration of temperatures onto a spatial map are future integration work.

## Go2 LiDAR, mapping and navigation

```mermaid
flowchart LR
    Odom[Go2 raw LiDAR odometry] --> Sync[Timestamp bridge]
    Cloud[Go2 raw deskewed cloud] --> Convert[PointCloud-to-LaserScan]
    Cloud --> Sync
    Convert -->|scan| Sync
    Sync -->|scan_synced| SLAM[SLAM Toolbox mapper]
    SLAM -->|map| Saver[Occupancy YAML and PGM]
    Saver --> Map[Map server]
    Map --> AMCL[AMCL]
    Sync -->|scan_synced with runbook parameters| AMCL
    Sync -->|odom_synced and odom to base_link TF| Nav2[Nav2 costmaps, planner and controller]
    Sync -->|scan_synced| Nav2
    AMCL -->|map to odom TF| Nav2
    Map -->|map| Nav2
    Nav2 --> Cmd[ROS cmd_vel]
```

The bridge subscribes to `/utlidar/robot_odom`, `/utlidar/cloud_deskewed` and `/scan`. It publishes `/odom_synced`, `/cloud_deskewed_synced` and `/scan_synced`. Sensor QoS is used for the cloud and scan. Corrected odometry and TF share a stamp. The sensor-to-`base_link` transform comes from the deployment. Run one `odom → base_link` broadcaster and one `map → odom` broadcaster. In mapping mode SLAM Toolbox owns `map → odom`. In navigation mode AMCL owns it. Keep all nodes on one coherent clock.

## ROS and SDK process boundary

```mermaid
flowchart LR
    subgraph ROS[ROS Foxy and CycloneDDS process environment]
        Nav2[Nav2] -->|cmd_vel| Bridge[Go2 movement bridge]
        Inputs[Scan, AMCL and stop inputs] -.-> Bridge
        Bridge -. Goal cancellation .-> Nav2
    end
    subgraph SDK[Separate Unitree SDK2 process environment]
        Worker[Go2 SDK worker] -.-> Robot[Go2 command interface]
        Controller[Physical controller] -.-> Worker
    end
    Bridge -. Deployed IPC .-> Worker
    Worker -. Controller and worker status .-> Bridge
```

The Go2 hosts the deployed bridge and SDK worker. Separate processes avoid DDS initialisation conflicts. Use the robot’s IPC and launch settings.

## Navigation dry-run safeguards

```mermaid
flowchart TD
    Start[Explicit start] --> Dry[Dry run by default]
    Dry --> Gate{Controller, command, worker, scan and pose checks pass?}
    Gate -->|Yes| Log[Record bounded command in dry run]
    Gate -->|Stop or fault| Stop[Stop forwarding and cancel goal]
    Log --> Gate
    Stop --> Latch[Remain stopped pending explicit restart]
    Latch --> Start
```

Use the Go2’s deployed thresholds. The [handover checklist](project_handover.md#navigation-movement-handoff) covers the bounds, watchdogs and stop conditions.

## D1 control and thermal data

```mermaid
flowchart LR
    Keys[Keyboard] --> Controller[D1 C++ controller]
    Controller -->|rt/arm_Command| Arm[Unitree D1]
    Arm -->|current_servo_angle| Controller
    Arm --> Recorder[Joint recorder]
    Recorder --> CSV[recorded_angles.csv]
    CSV --> Replay[Joint replay]
    Replay -->|rt/arm_Command| Arm
    Controller --> Log[pose_log.csv]
```

```mermaid
flowchart LR
    JPG[Original camera JPG and file mtime] --> Extract[Decode embedded temperature matrix and RGB]
    Pose[D1 pose_log.csv] --> Match[Match timestamp to pose window]
    JPG --> Match
    Match --> Output[Per-image and inspection outputs]
    Extract --> Output
    Output --> Dash[Streamlit dashboard]
    Output --> Repeat[Optional repeatability tool]
```

Each plot renders temperatures from the camera payload. A timestamp can associate a frame with a D1 Low, Mid or High interval. Spatial position and calibrated camera registration would require additional transforms, synchronisation and integration work.
