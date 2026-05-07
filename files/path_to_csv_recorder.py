#!/usr/bin/env python3
# ============================================================================
# Name        : path_to_csv_recorder.py
# Author      : Edges For Training
# Run Command :
#   ros2 run <your_package_name> path_to_csv_recorder.py --ros-args \
#     -p odom_topic:=<use_it_only_if_you_want_to_override_default> \
#     -p csv_file:=<output_file_absolute_path> \
#     -p sample_hz:=10.0
#     Example: 
#   ros2 run edges_communication_pkg path_to_csv_recorder.py --ros-args \
#     -p csv_file:=/home/mustafa/path.csv \
#     -p sample_hz:=10.0
# ============================================================================

import math
import csv
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry


# ------------------- Helper Function -------------------
def quat_to_yaw(x, y, z, w):
    """
    Convert quaternion orientation to yaw angle (rotation around Z axis).
    Odometry gives orientation as quaternion, but we store yaw in CSV for simplicity.
    """
    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    return math.atan2(siny_cosp, cosy_cosp)


class PathToCSVRecorder(Node):
    """
    This node records the robot path during navigation.

    What it does:
    1) Subscribes to robot odometry topic (e.g., /odom or /leader/odom)
    2) Samples robot pose at a fixed rate (sample_hz)
    3) Saves time, x, y, yaw into a CSV file

    Output CSV columns:
    t_sec, x_m, y_m, yaw_rad
    """

    def __init__(self):
        super().__init__('path_to_csv_recorder')

        # ------------------- Parameters -------------------
        # odom_topic: odometry topic to subscribe to
        # csv_file: output file location
        # sample_hz: how often we store data (Hz)
        # min_dist: only store a new point if the robot moved at least this distance
        self.declare_parameter('odom_topic', '/odom')
        self.declare_parameter('csv_file', '/tmp/leader_path.csv')
        self.declare_parameter('sample_hz', 10.0)
        self.declare_parameter('min_dist', 0.02)

        self.odom_topic = self.get_parameter('odom_topic').value
        self.csv_file = self.get_parameter('csv_file').value
        self.sample_hz = float(self.get_parameter('sample_hz').value)
        self.min_dist = float(self.get_parameter('min_dist').value)

        # ------------------- State Variables -------------------
        # start_time: used to compute time since node started
        self.start_time = self.get_clock().now()

        # latest_pose: will be updated whenever we receive a new odometry message
        self.latest_pose = None

        # last_x/last_y: used to decide if we moved enough to store a new point
        self.last_x = None
        self.last_y = None

        # ------------------- CSV File Setup -------------------
        # Open CSV file and write header once
        self.f = open(self.csv_file, 'w', newline='')
        self.writer = csv.writer(self.f)
        self.writer.writerow(['t_sec', 'x_m', 'y_m', 'yaw_rad'])
        self.f.flush()

        # ============================================================
        # TODO :
        #   1) Create a subscription to read Odometry from self.odom_topic
        #   2) Create a timer that calls self.timer_cb at (1.0 / sample_hz)
        #
        # HINT:
        #   Subscription should call: self.odom_cb
        #   Timer should call: self.timer_cb
        # ============================================================


        self.get_logger().info(f"[Recorder] Ready. Will record from: {self.odom_topic}")
        self.get_logger().info(f"[Recorder] Output CSV: {self.csv_file}")

    # ------------------- Subscriber Callback -------------------
    def odom_cb(self, msg: Odometry):
        """
        This callback runs every time an Odometry message is received.

        We do NOT write to CSV here directly.
        Instead, we store the latest pose in memory, and the timer will log it
        at a fixed sample rate.
        """
        self.latest_pose = msg.pose.pose

    # ------------------- Timer Callback -------------------
    def timer_cb(self):
        """
        This function runs periodically (based on sample_hz).
        It writes a new row to the CSV if:
        - We have received at least one odom message
        - The robot moved more than min_dist since last saved point
        """
        if self.latest_pose is None:
            # No odometry received yet
            return

        # Extract x, y position
        x = float(self.latest_pose.position.x)
        y = float(self.latest_pose.position.y)

        # Extract yaw from quaternion
        q = self.latest_pose.orientation
        yaw = quat_to_yaw(q.x, q.y, q.z, q.w)

        # Only save if moved enough (reduces file size + noise)
        if self.last_x is not None:
            if math.hypot(x - self.last_x, y - self.last_y) < self.min_dist:
                return

        # Time since start (seconds)
        t = (self.get_clock().now() - self.start_time).nanoseconds / 1e9

        # Save a row in CSV
        self.writer.writerow([round(t, 4), round(x, 4), round(y, 4), round(yaw, 4)])
        self.f.flush()

        # Update last stored position
        self.last_x, self.last_y = x, y

    # ------------------- Cleanup -------------------
    def destroy_node(self):
        """
        When the node shuts down, close the file cleanly.
        """
        try:
            self.f.close()
        except Exception:
            pass
        super().destroy_node()


def main():
    rclpy.init()
    node = PathToCSVRecorder()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
