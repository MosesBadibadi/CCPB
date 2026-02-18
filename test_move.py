#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time

class TestMove(Node):
    def __init__(self):
        super().__init__('test_move')
        self.publisher_ = self.create_publisher(Twist, 'cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.timer_callback)
        self.start_time = time.time()
        self.get_logger().info('Moving robot forward for 2 seconds...')

    def timer_callback(self):
        msg = Twist()
        if time.time() - self.start_time < 2.0:
            msg.linear.x = 0.1  # Slow forward
            msg.angular.z = 0.0
        else:
            msg.linear.x = 0.0
            msg.angular.z = 0.0
            self.get_logger().info('Stopping robot.')
            rclpy.shutdown()
        
        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    test_move = TestMove()
    rclpy.spin(test_move)

if __name__ == '__main__':
    main()
