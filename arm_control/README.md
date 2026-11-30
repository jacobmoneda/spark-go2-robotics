# Unitree D1 arm control

The D1 positions the thermal camera at repeatable inspection heights. `multiple_joint_angle_control` is the inspection controller supported by the local source history. It reads DDS servo feedback and publishes angle and torque commands through Unitree SDK2. Low-level command demos and the teaching tools are separate executables. `pose_log.csv` links the inspection sequence to thermal frames by timestamp.

## Build and configure

Use Linux with a C++17 compiler, CMake, the robot-compatible Unitree SDK2, Cyclone DDS C and C++ libraries and the corresponding Iceoryx headers. The supplied CMake uses `/usr/local/include/ddscxx`, `/usr/local/include/iceoryx/v2.0.2`, `/usr/local/include/unitree`, and links `unitree_sdk2`, `ddsc`, `ddscxx`, `pthread` and `rt`. The generated messages report Cyclone DDS 0.10.2. Confirm the deployed SDK revision and ABI with the robot owner. The reported version is that of the generator. See the [installation guide](../docs/installation_guide.md#d1-arm) and [Unitree SDK2 installation instructions](https://github.com/unitreerobotics/unitree_sdk2#installation).

From the checkout root:

```bash
cmake -S arm_control -B arm_control/build
cmake --build arm_control/build --parallel
```

The programs initialise Unitree DDS domain `0` without a command-line interface selector. Check the robot-facing network against the deployment record. Use separate SDK and ROS shells. In the SDK shell, verify the domain, DDS library paths and D1 power and connection before operations. The [hardware guide](../docs/hardware_requirements.md#d1-and-camera-setup) covers mounting and clearance.

## Execution and keyboard commands

On the Go2, use `/home/unitree/D1_arm_recordnreplay`. Check feedback with `get_arm_joint_angle` before using the controller. The example below uses the consolidated checkout and keeps CSVs outside source control.

```bash
mkdir -p arm_control/runs/inspection
cd arm_control/runs/inspection
../../build/get_arm_joint_angle
# Exit the monitor before launching the command-capable controller.
../../build/multiple_joint_angle_control
```

The terminal uses standard input. Enter the key and press Enter. For the individual poses, `MoveTo` preserves the current gripper position.

| Keys | Effect |
| --- | --- |
| `h`, `l`, `m`, `u` | Home, Low, Mid, High |
| `1`, `2`, `3` | Swivel wrist left, middle, right |
| `g` | Toggle between the configured open and camera hold positions, based on feedback |
| `p` | Print live joint feedback |
| `s` | Send the most recently received joint position as the hold target |
| `e`, `x` | Enable or disable torque. Disabling torque can let the loaded arm drop. |
| `i` | Run the local Home → Low → Mid → High → Home inspection sequence, with 20-second capture intervals and pose logging |
| `d` | Print a diagnostic series for J3–J6. This key is implemented but absent from the on-screen menu. |
| `q` | Exit the controller process |

The active preset constants in degrees are in [the controller source](src/multiple_joint_angle_control.cpp). The older, horizontal-wrist High pose is a commented alternative. The two timed sequence clocks are the arm host wall clock for `pose_log.csv` and the camera file modification time for image matching. Align the clock and time zone before capture.

## Reported camera reach

Approximate inspection heights from the research setup:

| Pose | Go2 standing | Go2 sitting |
| --- | --- | --- |
| Low | 0.68 m | 0.43 m |
| Mid | 0.88 m | 0.63 m |
| High | 1.1 m, aiming up to about 1.6 m with a roughly 45° tilt | 0.86 m |

The original D1 showed visible vibration in High. A second D1 was steadier at the same pose in the October comparison. Check the fitted arm and camera at High before using that pose for repeat measurements.

## Teaching and replay

Use separate terminals in the same `arm_control/runs/inspection` directory for the included programs. Support the arm and follow the site-approved procedure before `../../build/joint_disable_control` releases torque for hand-guided teaching. `../../build/record_joint_angles` writes headerless rows of seven feedback values to `recorded_angles.csv`, overwriting an existing file of that name. Use Ctrl+C to stop recording. Review the trajectory, workspace clearance, and load before `../../build/joint_enable_control` and then `../../build/replay_joint_angles`. Replay commands the file in order with 100 ms between frames. The recorder follows the feedback message rate.

`joint_angle_control` and `arm_zero_control` are retained low-level demos with fixed command values. Keep them out of the normal inspection workflow. The protected [operating procedure](../docs/operating_guide.md#d1-and-thermal-inspection) applies to all command executables.

## Testing and troubleshooting

Run `python -m unittest discover -s tests/arm_control -v` from the root for target, source and generated DDS object checks. Build the SDK-linked targets on the deployment Linux image before testing feedback. If there are undefined references to generated DDS types, confirm that the appropriate `src/msg/*.cpp` is linked and that the DDS headers match the linked library. See [troubleshooting](../docs/troubleshooting.md#d1-arm) and [known limitations](../docs/known_limitations.md#d1-arm).

The console hold and torque controls require the command loop to be responsive. During pose waits and the timed sequence the loop is blocked. Arrange an independent stop method and keep the arm supported when torque is disabled. The current implementation can log an interval after the pose timed out, so review console feedback and the capture before relying on the label.
