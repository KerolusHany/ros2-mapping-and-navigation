import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import csv
import os
from math import atan2
from tf_transformations import euler_from_quaternion


class PathRecorder(Node):

    def __init__(self):
        super().__init__('path_recorder')

        # ---- PARAMETERS ----
        self.declare_parameter('save_period', 0.1)
        self.save_period = self.get_parameter('save_period').value

        # ---- FILE SETUP ----
        self.file_path = os.path.join(
            os.getcwd(), 'path.csv'
        )

        self.file = open(self.file_path, 'w', newline='')
        self.writer = csv.writer(self.file)
        self.writer.writerow(['time', 'x', 'y', 'yaw'])

        # ---- STATE ----
        self.last_odom = None
        self.start_time = self.get_clock().now()

        # ---- SUBSCRIBER ----
        self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        # ---- TIMER ----
        self.create_timer(self.save_period, self.save_pose)

        self.get_logger().info('Path Recorder Started')

    def odom_callback(self, msg):
        self.last_odom = msg

    def save_pose(self):
        if self.last_odom is None:
            return

        pos = self.last_odom.pose.pose.position
        ori = self.last_odom.pose.pose.orientation

        _, _, yaw = euler_from_quaternion(
            [ori.x, ori.y, ori.z, ori.w]
        )

        time_sec = (
            self.get_clock().now() - self.start_time
        ).nanoseconds * 1e-9

        self.writer.writerow([
            round(time_sec, 3),
            round(pos.x, 3),
            round(pos.y, 3),
            round(yaw, 3)
        ])

    def destroy_node(self):
        self.file.close()
        super().destroy_node()


def main():
    rclpy.init()
    node = PathRecorder()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
