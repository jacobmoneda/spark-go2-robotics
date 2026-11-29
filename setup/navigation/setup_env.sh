#!/usr/bin/env bash
# Source in a ROS-only shell. The SDK worker uses a separate environment.
if [[ ${BASH_SOURCE[0]} == "$0" ]]; then
    printf '%s\n' 'Source this file from a Bash shell.' >&2
    exit 1
fi

if [[ ! -r "${GO2_ROS_SETUP:-/opt/ros/foxy/setup.bash}" ]]; then
    printf '%s\n' 'Set GO2_ROS_SETUP to a readable ROS 2 Foxy setup.bash.' >&2
    return 1
fi

source "${GO2_ROS_SETUP:-/opt/ros/foxy/setup.bash}" || return 1
if [[ ${ROS_DISTRO:-} != foxy ]]; then
    printf '%s\n' 'The sourced ROS distribution must be Foxy.' >&2
    return 1
fi

if [[ -n ${GO2_NAV_OVERLAY:-} ]]; then
    if [[ ! -r "$GO2_NAV_OVERLAY" ]]; then
        printf '%s\n' 'GO2_NAV_OVERLAY must identify a readable overlay local_setup.bash.' >&2
        return 1
    fi
    source "$GO2_NAV_OVERLAY" || return 1
fi

export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
