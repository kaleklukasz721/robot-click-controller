#!/usr/bin/env python3
import rclpy
from builtin_interfaces.msg import Duration
from geometry_msgs.msg import Point, Twist
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

UR5_JOINTS = [
    'shoulder_pan_joint', 'shoulder_lift_joint', 'elbow_joint',
    'wrist_1_joint', 'wrist_2_joint', 'wrist_3_joint',
]


class RobotControllerNode(Node):
    def __init__(self):
        super().__init__('robot_controller_node')
        self.declare_parameter('robot_type', 'turtlebot')
        self.declare_parameter('window_height', 512.0)
        self.declare_parameter('linear_speed', 0.2)
        self.declare_parameter('ur5_step_rad', 0.15)
        self.declare_parameter('ur5_duration_sec', 1.0)
        self.declare_parameter('ur5_topic', '/scaled_joint_trajectory_controller/joint_trajectory')

        self.robot_type = str(self.get_parameter('robot_type').value).lower()
        self.window_height = float(self.get_parameter('window_height').value)
        self.linear_speed = float(self.get_parameter('linear_speed').value)
        self.ur5_step = float(self.get_parameter('ur5_step_rad').value)
        self.ur5_duration = float(self.get_parameter('ur5_duration_sec').value)
        self.cmd_vel_value = 0.0
        self.ur5_positions = [0.0, -1.57, 1.57, -1.57, 0.0, 0.0]

        self.sub = self.create_subscription(Point, '/clicked_point_2d', self.point_callback, 10)
        if self.robot_type == 'ur5':
                        ur5_topic = str(self.get_parameter('ur5_topic').value)
            self.ur5_pub = self.create_publisher(JointTrajectory, ur5_topic, 10)
            self.get_logger().info(f'UR5: wysylam trajektorie na {ur5_topic}')
            self.timer = self.create_timer(0.2, self.publish_ur5)
        else:
            self.robot_type = 'turtlebot'
            self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
            self.timer = self.create_timer(0.1, self.publish_turtlebot)

    def point_callback(self, msg: Point):
        above = msg.y < (self.window_height / 2.0)
        if self.robot_type == 'turtlebot':
            self.cmd_vel_value = self.linear_speed if above else -self.linear_speed
        else:
            delta = self.ur5_step if above else -self.ur5_step
            self.ur5_positions[1] = max(-3.14, min(0.0, self.ur5_positions[1] - delta))
            self.ur5_positions[2] = max(-2.8, min(2.8, self.ur5_positions[2] + 0.5 * delta))

    def publish_turtlebot(self):
        msg = Twist()
        msg.linear.x = self.cmd_vel_value
        self.cmd_vel_pub.publish(msg)

    def publish_ur5(self):
        traj = JointTrajectory()
        traj.header.stamp = self.get_clock().now().to_msg()
        traj.joint_names = UR5_JOINTS
        pt = JointTrajectoryPoint(positions=list(self.ur5_positions))
        sec = int(self.ur5_duration)
        pt.time_from_start = Duration(sec=sec, nanosec=int((self.ur5_duration - sec) * 1e9))
        traj.points = [pt]
        self.ur5_pub.publish(traj)


def main(args=None):
    rclpy.init(args=args)
    node = RobotControllerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
