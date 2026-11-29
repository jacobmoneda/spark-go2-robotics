# Installation guide

Install each module on its own target. Start from the repository root except where commands explicitly change directories. Confirm the existing Go2/Jetson image and workspace configuration before installing packages there.

## Navigation

The target is ROS 2 Foxy on Ubuntu 20.04, typically on the Jetson Orin Nano. ROS dependencies include `rclpy`, `builtin_interfaces`, `nav_msgs`, `sensor_msgs`, `geometry_msgs`, `tf2_ros`, `rmw_cyclonedds_cpp`, SLAM Toolbox, Nav2, RViz and `pointcloud_to_laserscan`. The packaged overlay also requires `ament_cmake`, `launch_ros`, `nav2_common` and `navigation2`. Nav2 recovery and waypoint packages must match the Foxy underlay. The TurtleBot3 simulation launchers are retained for overlay completeness and require Gazebo ROS, TurtleBot3 models and packages, and `robot_state_publisher` to run those examples.

On an Ubuntu 20.04 host with the project’s approved Foxy package source already configured, identify available versions before installing missing packages. Foxy reached end of life in 2023, so use the deployment image, a retained package mirror or archived binaries for reproducibility. [ROS 2 Foxy documentation](https://docs.ros.org/en/foxy/) · [Navigation2 Foxy 0.4.7 release](https://github.com/ros2-gbp/navigation2-release#navigation2-foxy---047-1)

```bash
sudo apt install python3-colcon-common-extensions ros-foxy-rmw-cyclonedds-cpp \
  ros-foxy-rclpy ros-foxy-tf2-ros ros-foxy-slam-toolbox \
  ros-foxy-navigation2 ros-foxy-nav2-bringup ros-foxy-rviz2 \
  ros-foxy-pointcloud-to-laserscan

export REPO="$PWD"
source "$REPO/setup/navigation/setup_env.sh"
cd "$REPO/navigation/nav2"
colcon build --base-paths src --packages-select nav2_bringup --symlink-install \
  --cmake-args -DBUILD_TESTING=OFF
export GO2_NAV_OVERLAY="$REPO/navigation/nav2/install/local_setup.bash"
source "$GO2_NAV_OVERLAY"
ros2 pkg prefix nav2_bringup
ros2 pkg executables pointcloud_to_laserscan
ros2 launch nav2_bringup localization_launch.py --show-args
ros2 launch nav2_bringup navigation_launch.py --show-args
```

`ros2 pkg prefix nav2_bringup` should resolve to this overlay. The preserved `package.xml` identifies `0.4.7`. Record installed packages and architectures with `dpkg-query -W 'ros-foxy-*'` from the reference machine, along with the supported LiDAR firmware, interface name and DDS domain. PyYAML is needed only for the repository's offline configuration checks.

## D1 arm

Use the D1-capable Unitree SDK2 revision from the project’s robot image, Linux toolchain with C++17, CMake, and matching Cyclone DDS C/C++ and Iceoryx libraries. The original CMake assumes SDK headers and libraries under `/usr/local` and Iceoryx headers at `/usr/local/include/iceoryx/v2.0.2`. Generated messages are marked Cyclone DDS 0.10.2. Record the deployed revision and target architecture before provisioning a clean host. The exact ARM SDK revision is missing from the handover inputs. [Unitree SDK2 installation](https://github.com/unitreerobotics/unitree_sdk2#installation) · [Unitree D1 services](https://support.unitree.com/home/zh/developer/D1Arm_services)

Obtain the vendor package or repository checkout authorised for this robot and follow its build and installation instructions. Install or expose the matching SDK to the Linux compiler and linker. Then run:

```bash
cmake -S arm_control -B arm_control/build
cmake --build arm_control/build --parallel
```

Inspect any errors about `unitree/robot/channel`, `dds` or `iceoryx` against the actual include and library locations. A compiler can successfully configure this CMake project before those dependencies are available. Building and linking all targets is the dependency check. See the [arm README](../arm_control/README.md) for paths and execution.

## Thermal processor

Use a separate venv on the analysis workstation. The source Dev Container used Python 3.11. The offline test host uses Python 3.12.4 with NumPy 2.5.1, matplotlib 3.10.1, pandas 2.2.3, Streamlit 1.66.1, Plotly 6.0.1 and Pillow 11.1.0. `requirements.txt` retains the source dependency names without pinning workstation-specific versions.

```bash
cd thermal_processing
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

On Windows use `.venv\Scripts\Activate.ps1`. Start the CLI and dashboard from this directory. See [Thermal processing](../thermal_processing/README.md) for data layout, fixture generation and commands.

## Offline installations

- **Navigation** Export the reference host’s installed package/version list and preserve the image or approved Ubuntu and Foxy package archives with the correct architecture and complete dependencies. Use a local APT mirror or a staged set of `.deb` packages. Keep the project overlay in source form and rebuild it on the target.
- **D1** Retain the approved SDK revision and any prebuilt libraries and headers with their vendor terms and version information. Provide matching Linux packages or an image for the CMake toolchain. Rebuild from the preserved project source on the target.
- **Thermal** On a connected machine matching the offline target’s OS, Python minor version and CPU, run `python -m pip download --only-binary=:all: -r requirements.txt -d /path/to/wheelhouse`. Transfer the wheelhouse through approved storage, then install in the target venv using `python -m pip install --no-index --find-links /path/to/wheelhouse -r requirements.txt`. Record `python -m pip freeze` after validation. Keep the wheelhouse outside source control.
