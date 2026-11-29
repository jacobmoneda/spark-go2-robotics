#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from builtin_interfaces.msg import Time
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan, PointCloud2
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster


NS = 1_000_000_000


class TimeSyncBridge(Node):

    def __init__(self):
        super().__init__("go2_time_sync_bridge")

        self.offset_ns = None
        self.tf_broadcaster = TransformBroadcaster(self)

        self.scan_pub = self.create_publisher(
            LaserScan,
            "/scan_synced",
            qos_profile_sensor_data
        )

        self.cloud_pub = self.create_publisher(
            PointCloud2,
            "/cloud_deskewed_synced",
            qos_profile_sensor_data
        )

        self.odom_pub = self.create_publisher(
            Odometry,
            "/odom_synced",
            10
        )

        self.create_subscription(
            Odometry,
            "/utlidar/robot_odom",
            self.odom_callback,
            qos_profile_sensor_data
        )

        self.create_subscription(
            LaserScan,
            "/scan",
            self.scan_callback,
            qos_profile_sensor_data
        )

        self.create_subscription(
            PointCloud2,
            "/utlidar/cloud_deskewed",
            self.cloud_callback,
            qos_profile_sensor_data
        )

        self.get_logger().info(
            "Waiting for odometry to calculate time offset..."
        )

    def original_ns(self, stamp):
        return stamp.sec * NS + stamp.nanosec

    def corrected_stamp(self, stamp):
        corrected = self.original_ns(stamp) + self.offset_ns

        return Time(
            sec=int(corrected // NS),
            nanosec=int(corrected % NS)
        )

    def odom_callback(self, msg):
        if (msg.header.frame_id != "odom" or
                msg.child_frame_id != "base_link"):
            self.get_logger().error(
                "Unexpected odometry frames"
            )
            return

        raw_ns = self.original_ns(msg.header.stamp)

        # Calculate the offset once and apply it to
        # every subsequent scan and odometry message.
        if self.offset_ns is None:
            now_ns = self.get_clock().now().nanoseconds
            self.offset_ns = now_ns - raw_ns

            self.get_logger().info(
                "Applying shared time offset: {:.3f} s".format(
                    self.offset_ns / NS
                )
            )

        new_stamp = self.corrected_stamp(msg.header.stamp)

        # Publish corrected odometry.
        msg.header.stamp = new_stamp
        self.odom_pub.publish(msg)

        # Publish matching odom -> base_link TF.
        transform = TransformStamped()

        transform.header.stamp = new_stamp
        transform.header.frame_id = "odom"
        transform.child_frame_id = "base_link"

        transform.transform.translation.x = (
            msg.pose.pose.position.x
        )
        transform.transform.translation.y = (
            msg.pose.pose.position.y
        )
        transform.transform.translation.z = (
            msg.pose.pose.position.z
        )
        transform.transform.rotation = (
            msg.pose.pose.orientation
        )

        self.tf_broadcaster.sendTransform(transform)

    def cloud_callback(self, msg):
        if self.offset_ns is None:
            return

        msg.header.stamp = self.corrected_stamp(msg.header.stamp)
        self.cloud_pub.publish(msg)

    def scan_callback(self, msg):
        if self.offset_ns is None:
            return

        msg.header.stamp = self.corrected_stamp(
            msg.header.stamp
        )

        self.scan_pub.publish(msg)


def main():
    rclpy.init()
    node = TimeSyncBridge()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
