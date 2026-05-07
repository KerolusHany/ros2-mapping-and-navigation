import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
import csv
import math
import time


class TurtlePlayer(Node):

    def __init__(self):
        super().__init__('turtle_player')

        self.cmd_pub = self.create_publisher(
            Twist, '/turtle1/cmd_vel', 10
        )

        self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10
        )

        self.pose = None
        self.path = []

        self.load_path()
        self.get_logger().info('Waiting 5 seconds...')
        time.sleep(5)

        self.timer = self.create_timer(0.05, self.follow_path)

    def load_path(self):
        with open('path.csv', 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if float(row['time']) >= 5.0:
                    self.path.append(row)

        self.get_logger().info(
            f'Loaded {len(self.path)} points'
        )

    def pose_callback(self, msg):
        self.pose = msg

    def follow_path(self):
        if not self.path or self.pose is None:
            return

        target = self.path[0]
        tx = float(target['x'])
        ty = float(target['y'])

        dx = tx - self.pose.x
        dy = ty - self.pose.y
        distance = math.sqrt(dx**2 + dy**2)

        angle_target = math.atan2(dy, dx)
        angle_error = angle_target - self.pose.theta

        cmd = Twist()
        cmd.linear.x = min(1.5 * distance, 2.0)
        cmd.angular.z = 4.0 * angle_error

        self.cmd_pub.publish(cmd)

        if distance < 0.1:
            self.path.pop(0)


def main():
    rclpy.init()
    node = TurtlePlayer()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == '__main__':
    main()

