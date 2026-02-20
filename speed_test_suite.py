#!/usr/bin/env python3

import os
import subprocess
import time
import yaml
import sys

# Path to the nav2_params.yaml
CONFIG_PATH = os.path.expanduser('~/ros2_ws/src/CCPB/ntu_robotsim/config/nav2/nav2_params.yaml')

def update_speed(speed):
    print(f"\n[SYSTEM] Updating max velocity to {speed} m/s...")
    with open(CONFIG_PATH, 'r') as f:
        config = yaml.safe_load(f)
    
    # Update max_vel_x and desired_linear_vel
    config['controller_server']['ros__parameters']['FollowPath']['max_vel_x'] = float(speed)
    config['controller_server']['ros__parameters']['FollowPath']['desired_linear_vel'] = float(speed)
    
    with open(CONFIG_PATH, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    
    print("[SYSTEM] Config updated. Please restart your navigation launch in the other terminal.")

def run_test():
    print("[SYSTEM] Starting experimental run (Streaming output below)...")
    process = subprocess.Popen(['python3', 'portfolio_b_experiment.py'], 
                               stdout=subprocess.PIPE, 
                               stderr=subprocess.STDOUT, 
                               text=True)
    
    full_output = []
    for line in process.stdout:
        print(line, end='')
        full_output.append(line)
    
    process.wait()
    return "".join(full_output)

def main():
    speeds = [0.1, 0.25, 0.5]
    results_summary = []

    print("=== AUTOMATED SPEED TEST SUITE ===")
    
    for speed in speeds:
        update_speed(speed)
        input(f"-> STEP: Restart the launch file, wait for map/robot, then press ENTER to test {speed} m/s...")
        
        output = run_test()
        
        if "FINAL RESULTS" in output:
            res_part = output.split("--- FINAL RESULTS ---")[-1].strip()
            results_summary.append(f"Speed: {speed}m/s | {res_part}")
        else:
            results_summary.append(f"Speed: {speed}m/s | Result: FAILED")

    print("\n" + "="*30)
    print("FINAL SUMMARY FOR YOUR TABLE:")
    for res in results_summary:
        print(res)
    print("="*30)

if __name__ == "__main__":
    main()
