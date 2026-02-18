#!/usr/bin/env python3

import os
import subprocess
import time
import yaml

# Path to the nav2_params.yaml
CONFIG_PATH = os.path.expanduser('~/ros2_ws/src/ntu_robotsim_nav2/ntu_robotsim/config/nav2/nav2_params.yaml')

def update_speed(speed):
    print(f"
[SYSTEM] Updating max velocity to {speed} m/s...")
    with open(CONFIG_PATH, 'r') as f:
        config = yaml.safe_load(f)
    
    # Update max_vel_x in the controller_server
    config['controller_server']['ros__parameters']['FollowPath']['max_vel_x'] = float(speed)
    
    with open(CONFIG_PATH, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    
    # Note: We don't need to rebuild because of --symlink-install, 
    # but we DO need to restart the navigation launch file.
    print("[SYSTEM] Config updated. Please restart your navigation launch in the other terminal.")

def run_test():
    print("[SYSTEM] Starting experimental run...")
    result = subprocess.run(['python3', 'portfolio_b_experiment.py'], capture_output=True, text=True)
    print(result.stdout)
    return result.stdout

def main():
    speeds = [0.1, 0.25, 0.5]
    results_summary = []

    print("=== AUTOMATED SPEED TEST SUITE ===")
    print("Requirement: Ensure 'ros2 launch ntu_robotsim navigation.launch.py' is running.")
    
    for speed in speeds:
        update_speed(speed)
        input(f"-> STEP: Restart the launch file now, localize the robot, then press ENTER to test {speed} m/s...")
        
        output = run_test()
        results_summary.append(f"Speed: {speed}m/s | Result: {output.strip().split('--- Experiment Results ---')[-1] if 'SUCCESS' in output else 'FAILED'}")

    print("
" + "="*30)
    print("FINAL SUMMARY FOR YOUR TABLE:")
    for res in results_summary:
        print(res)
    print("="*30)

if __name__ == "__main__":
    main()
