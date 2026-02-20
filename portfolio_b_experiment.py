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
        self.subscription = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        self.last_pose = None
        self.path_length = 0.0
        self.start_time = None
        self.active = False

    def odom_callback(self, msg):
        if not self.active: return
        curr = msg.pose.pose.position
        if self.last_pose:
            step_dist = math.sqrt((curr.x-self.last_pose.x)**2 + (curr.y-self.last_pose.y)**2)
            # JITTER FILTER: Ignore jumps > 0.5m (Physically impossible for this robot)
            if step_dist < 0.5:
                self.path_length += step_dist
        self.last_pose = curr

    def start_experiment(self):
        self.path_length = 0.0
        self.start_time = time.time()
        self.active = True

    def stop_experiment(self):
        self.active = False
        return time.time() - self.start_time, self.path_length

def main():
    rclpy.init()
    monitor = ExperimentMonitor()
    navigator = BasicNavigator()

    # Match the Gazebo spawn point
    initial_pose = PoseStamped()
    initial_pose.header.frame_id = 'map'
    initial_pose.header.stamp = navigator.get_clock().now().to_msg()
    initial_pose.pose.position.x = -2.0
    initial_pose.pose.position.y = 0.5
    initial_pose.pose.orientation.w = 1.0
    
    print("Initializing AMCL...")
    navigator.setInitialPose(initial_pose)
    navigator.waitUntilNav2Active()

    print("STABILIZING (15s)...")
    time.sleep(15)

    # Waypoints in very safe areas
    waypoints = [
        [-1.0, -1.0], # 1. Room exit
        [2.0, -3.0],  # 2. Bottom Right
        [3.0, 2.0],   # 3. Top Right
        [0.0, 0.0],   # 4. Center
        [-2.0, 0.5]   # 5. Return to Start (Safety Waypoint)
    ]

    monitor.start_experiment()
    success_count = 0
    
    for i, wp in enumerate(waypoints):
        goal = PoseStamped()
        goal.header.frame_id = 'map'
        goal.header.stamp = navigator.get_clock().now().to_msg()
        goal.pose.position.x = wp[0]
        goal.pose.position.y = wp[1]
        goal.pose.orientation.w = 1.0

        print(f'\n[MISSION {i+1}/{len(waypoints)}] Navigating to: {wp[0]}, {wp[1]}')
        navigator.goToPose(goal)
        
        while not navigator.isTaskComplete():
            rclpy.spin_once(monitor, timeout_sec=0.5)
            
        result = navigator.getResult()
        if result == TaskResult.SUCCEEDED:
            print(f'SUCCESS AT {i+1}')
            success_count += 1
        else:
            print(f'FAILED AT {i+1}')

    duration, length = monitor.stop_experiment()
    print(f'\n--- FINAL RESULTS ---')
    print(f'STATUS: {success_count}/{len(waypoints)} Waypoints Reached')
    print(f'TIME: {duration:.2f}s')
    print(f'DIST: {length:.2f}m')
    print(f'----------------------\n')
    rclpy.shutdown()

if __name__ == '__main__':
    main()
