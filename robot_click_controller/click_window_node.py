#!/usr/bin/env python3
import cv2
import numpy as np
import rclpy
from geometry_msgs.msg import Point
from rclpy.node import Node


class ClickWindowNode(Node):
    def __init__(self):
        super().__init__('click_window_node')
        self.declare_parameter('window_width', 700)
        self.declare_parameter('window_height', 512)
        self.declare_parameter('square_size', 20)

        self.width = int(self.get_parameter('window_width').value)
        self.height = int(self.get_parameter('window_height').value)
        self.square_size = int(self.get_parameter('square_size').value)

        self.pub = self.create_publisher(Point, '/clicked_point_2d', 10)
        self.last_point = None
        self.window_name = 'robot_control_ui'

        cv2.namedWindow(self.window_name, cv2.WINDOW_AUTOSIZE)
        cv2.setMouseCallback(self.window_name, self.on_mouse)
        self.timer = self.create_timer(0.05, self.update_ui)

    def on_mouse(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            self.last_point = (x, y)
            self.pub.publish(Point(x=float(x), y=float(y), z=0.0))

    def update_ui(self):
        canvas = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        mid_y = self.height // 2
        cv2.line(canvas, (0, mid_y), (self.width, mid_y), (90, 90, 90), 1)

        if self.last_point is not None:
            px, py = self.last_point
            half = self.square_size // 2
            cv2.rectangle(canvas, (px - half, py - half), (px + half, py + half), (0, 255, 0), 2)

        cv2.imshow(self.window_name, canvas)
        cv2.waitKey(20)

    def destroy_node(self):
        cv2.destroyAllWindows()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = ClickWindowNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
