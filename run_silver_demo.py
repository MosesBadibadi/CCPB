#!/usr/bin/env python3

import os
import subprocess
import time
import yaml

CONFIG_PATH = os.path.expanduser('~/ros2_ws/src/CCPB/ntu_robotsim/config/nav2/nav2_params.yaml')

def set_final_silver_config():
    print("[SYSTEM] Locking in Silver Configuration (NavFn + RPP)...")
    with open(CONFIG_PATH, 'r') as f:
        config = yaml.safe_load(f)
    
    # Set to stable Silver configuration
    config['planner_server']['ros__parameters']['GridBased']['plugin'] = "nav2_navfn_planner/NavfnPlanner"
    config['controller_server']['ros__parameters']['FollowPath']['plugin'] = "nav2_regulated_pure_pursuit_controller::RegulatedPurePursuitController"
    config['controller_server']['ros__parameters']['FollowPath']['max_vel_x'] = 0.25
    config['controller_server']['ros__parameters']['FollowPath']['desired_linear_vel'] = 0.25

    with open(CONFIG_PATH, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    
    print("\n!!! ACTION REQUIRED !!!")
    print("1. Go to Terminal 1 and Press Ctrl+C to stop the navigation.")
    print("2. Run the launch command again: ros2 launch ntu_robotsim navigation.launch.py")
    print("3. Wait for the map to appear in RViz.")
    input("4. Once ready, press ENTER here to start the Golden Run...")

def run_silver_mission():
    print("\n" + "="*40)
    print("CORE CHALLENGE & SILVER DEMONSTRATION")
    print("Configuration: NavFn + Regulated Pure Pursuit")
    print("Velocity: 0.25 m/s")
    print("="*40)
    
    try:
        subprocess.run(['python3', 'portfolio_b_experiment.py'], 
                      cwd=os.path.expanduser('~/ros2_ws/src/CCPB'))
    except KeyboardInterrupt:
        print("\nDemo stopped.")

if __name__ == "__main__":
    set_final_silver_config()
    run_silver_mission()
