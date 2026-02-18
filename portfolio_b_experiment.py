#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import math
import time

class ExperimentMonitor(Node):
    def __init__(self):
        super().__init__('experiment_monitor')
        self.subscription = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10)
        self.last_pose = None
        self.path_length = 0.0
        self.start_time = None
        self.end_time = None
        self.active = False

    def odom_callback(self, msg):
        if not self.active:
            return
        
        current_pose = msg.pose.pose.position
        if self.last_pose is not None:
            dist = math.sqrt(
                (current_pose.x - self.last_pose.x)**2 +
                (current_pose.y - self.last_pose.y)**2
            )
            self.path_length += dist
        self.last_pose = current_pose

    def start_experiment(self):
        self.path_length = 0.0
        self.start_time = time.time()
        self.active = True
        self.get_logger().info('Experiment started.')

    def stop_experiment(self):
        self.end_time = time.time()
        self.active = False
        self.get_logger().info('Experiment stopped.')
        return self.end_time - self.start_time, self.path_length

def main():
    rclpy.init()

    # Create monitor node
    monitor = ExperimentMonitor()
    navigator = BasicNavigator()

    # Wait for Nav2
    navigator.waitUntilNav2Active()

    # --- PORTFOLIO B WAYPOINTS ---
    # Pick one by uncommenting it:
    # waypoint = [-4.0, -4.0] # 1. Start room corner
    # waypoint = [-1.0, -4.0] # 2. Bottom corridor
    # waypoint = [3.5, -4.0]  # 3. Lower right corner
    # waypoint = [3.5, 3.5]   # 4. Upper right corner
    waypoint = [0.0, 0.0]   # 5. Center of maze (Current default)
    # -----------------------------

    # Define goal
    goal_pose = PoseStamped()
    goal_pose.header.frame_id = 'map'
    goal_pose.header.stamp = navigator.get_clock().now().to_msg()
    goal_pose.pose.position.x = waypoint[0]
    goal_pose.pose.position.y = waypoint[1]
    goal_pose.pose.orientation.w = 1.0

    # Start monitoring
    monitor.start_experiment()
    
    print(f'Sending goal to Waypoint: {waypoint[0]}, {waypoint[1]}')
    navigator.goToPose(goal_pose)

    # Increased timeout check for slow systems
    while not navigator.isTaskComplete():
        rclpy.spin_once(monitor, timeout_sec=0.5) # Increased spin timeout
        
    result = navigator.getResult()
    duration, length = monitor.stop_experiment()

    if result == TaskResult.SUCCEEDED:
        print('\n--- Experiment Results ---')
        print(f'Status: SUCCESS')
        print(f'Time: {duration:.2f} seconds')
        print(f'Path Length: {length:.2f} meters')
        print('--------------------------\n')
    else:
        print(f'Goal failed or canceled with status: {result}')

    rclpy.shutdown()

if __name__ == '__main__':
    main()
