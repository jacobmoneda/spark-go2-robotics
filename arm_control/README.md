# Unitree D1 arm control

`multiple_joint_angle_control` positions the thermal camera at repeatable inspection heights. It reads DDS servo feedback, publishes angle and torque commands through Unitree SDK2 and writes `pose_log.csv` for thermal frame matching. The earlier utilities and teaching tools remain in Git history.

## Build and configure

Use Linux with a C++17 compiler, CMake, the robot-compatible Unitree SDK2, Cyclone DDS C and C++ libraries and the corresponding Iceoryx headers. The CMake file uses `/usr/local/include/ddscxx`, `/usr/local/include/iceoryx/v2.0.2`, `/usr/local/include/unitree`, and links `unitree_sdk2`, `ddsc`, `ddscxx`, `pthread` and `rt`. The generated messages report Cyclone DDS 0.10.2. Check that your build uses the same SDK revision and ABI as the Go2. The DDS version above is the version used to generate the message files. See the [installation guide](../docs/installation_guide.md#d1-arm) and [Unitree SDK2 installation instructions](https://github.com/unitreerobotics/unitree_sdk2#installation).

From the checkout root:

```bash
cmake -S arm_control -B arm_control/build
cmake --build arm_control/build --parallel
```

The controller initialises Unitree DDS domain `0` without a command-line interface selector. Check the robot-facing network against the deployment record. Use separate SDK and ROS shells. In the SDK shell, verify the domain, DDS library paths and D1 power and connection before operations. The [hardware guide](../docs/hardware_requirements.md#d1-and-camera-setup) covers mounting and clearance.

## Execution and keyboard commands

On the Go2, use the existing deployment in `/home/unitree/D1_arm_recordnreplay`. In the consolidated checkout, run the following after building on Linux. Press `p` first to check joint feedback.

```bash
mkdir -p arm_control/runs/inspection
cd arm_control/runs/inspection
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

## Camera reach

The table shows approximate inspection heights for the tested Go2 and D1 setup.

| Pose | Go2 standing | Go2 sitting |
| --- | --- | --- |
| Low | 0.68 m | 0.43 m |
| Mid | 0.88 m | 0.63 m |
| High | 1.1 m, aiming up to about 1.6 m with a roughly 45° tilt | 0.86 m |

The first D1 vibrated in the High pose. The second D1 held the same pose more steadily in the October comparison. Check the fitted arm and camera at High before using that pose for repeat measurements.

## Testing and troubleshooting

Run `python -m unittest discover -s tests/arm_control -v` from the root for target, source and generated DDS object checks. Build the controller on the deployment Linux image before testing feedback. If there are undefined references to generated DDS types, confirm that the appropriate `src/msg/*.cpp` is linked and that the DDS headers match the linked library. See [troubleshooting](../docs/troubleshooting.md#d1-arm) and [known limitations](../docs/known_limitations.md#d1-arm).

The console hold and torque controls require the command loop to be responsive. During pose waits and the timed sequence the loop is blocked. Arrange an independent stop method and keep the arm supported when torque is disabled. The current implementation can log an interval after the pose timed out, so review console feedback and the capture before relying on the label.
