# Installation guide

Reuse the Go2’s installed SDK2, DDS configuration and Python scripts. [Go2 SSH and setup](operating_guide.md#1-connect-and-configure-ros)

## Navigation

Use the existing Ubuntu 20.04 and ROS 2 Foxy environment. The 26 November shell log found `slam_toolbox`, `pointcloud_to_laserscan` and `nav2_map_server` under `/opt/ros/foxy`. Source the Go2’s `/home/unitree/go2_nav2_ws/install/setup.bash` overlay before checking `nav2_bringup`. On a clean host, install from the project’s approved Foxy package mirror. The TurtleBot3 simulation examples also require Gazebo ROS and TurtleBot3 packages.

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

`ros2 pkg prefix nav2_bringup` should resolve to this overlay. Install PyYAML for the offline configuration tests.

## D1 arm

Build with C++17, CMake and D1-compatible SDK2, DDS and Iceoryx dependencies. Check the matching headers and libraries on the Go2 before building. [Arm dependencies](../arm_control/README.md#build-and-configure)

```bash
cmake -S arm_control -B arm_control/build
cmake --build arm_control/build --parallel
```

Build and link the inspection controller to verify the dependencies. [Arm controls](../arm_control/README.md)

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
