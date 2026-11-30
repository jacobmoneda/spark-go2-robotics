cmake_minimum_required(VERSION 3.5)
project(marm_code)

set(CMAKE_CXX_STANDARD 17)

# Include headers for DDS + Iceoryx + Unitree SDK
include_directories(
    /usr/local/include/ddscxx
    /usr/local/include/iceoryx/v2.0.2
    /usr/local/include/unitree
    src
    src/msg
)

# Link necessary libraries
link_libraries(
    unitree_sdk2
    ddsc
    ddscxx
    pthread
    rt
)

add_executable(multiple_joint_angle_control
    src/multiple_joint_angle_control.cpp
    src/msg/ArmString_.cpp
    src/msg/PubServoInfo_.cpp
)
