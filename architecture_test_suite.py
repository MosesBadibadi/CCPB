#!/usr/bin/env python3

import os
import subprocess
import yaml
import sys

# Path to the nav2_params.yaml
CONFIG_PATH = os.path.expanduser('~/ros2_ws/src/CCPB/ntu_robotsim/config/nav2/nav2_params.yaml')

def update_config(planner_plugin, controller_plugin, speed=0.25):
    print(f"\n[SYSTEM] Configuring: {planner_plugin} + {controller_plugin} at {speed} m/s")
    with open(CONFIG_PATH, 'r') as f:
        config = yaml.safe_load(f)
    
    config['planner_server']['ros__parameters']['GridBased']['plugin'] = planner_plugin
    config['controller_server']['ros__parameters']['FollowPath']['plugin'] = controller_plugin
    config['controller_server']['ros__parameters']['FollowPath']['max_vel_x'] = float(speed)
    
    if 'desired_linear_vel' in config['controller_server']['ros__parameters']['FollowPath']:
        config['controller_server']['ros__parameters']['FollowPath']['desired_linear_vel'] = float(speed)

    with open(CONFIG_PATH, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)

def run_mission():
    print("[SYSTEM] Starting 5-Waypoint Experiment (Streaming Output)...")
    exp_script = os.path.expanduser('~/ros2_ws/src/CCPB/portfolio_b_experiment.py')
    
    process = subprocess.Popen(['python3', exp_script], 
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
    tests = [
        {"name": "1. NavFn + DWB (Standard)", "p": "nav2_navfn_planner/NavfnPlanner", "c": "dwb_core::DWBLocalPlanner", "s": 0.25},
        {"name": "2. Theta* + DWB", "p": "nav2_theta_star_planner/ThetaStarPlanner", "c": "dwb_core::DWBLocalPlanner", "s": 0.25},
        {"name": "3. Smac 2D + DWB", "p": "nav2_smac_planner/SmacPlanner2D", "c": "dwb_core::DWBLocalPlanner", "s": 0.25},
        {"name": "4. NavFn + RPP (Stable)", "p": "nav2_navfn_planner/NavfnPlanner", "c": "nav2_regulated_pure_pursuit_controller::RegulatedPurePursuitController", "s": 0.25},
        {"name": "5. Baseline (Safe Slow)", "p": "nav2_navfn_planner/NavfnPlanner", "c": "dwb_core::DWBLocalPlanner", "s": 0.1}
    ]

    final_results = []

    print("="*50)
    print("PORTFOLIO B: CORE CHALLENGE ARCHITECTURE TEST SUITE")
    print("="*50)

    for test in tests:
        print(f"\n>>> SETTING UP TEST: {test['name']}")
        update_config(test['p'], test['c'], test['s'])
        
        print("\nACTION REQUIRED:")
        print("1. RESTART Terminal 1 (navigation.launch.py)")
        input("2. Press ENTER here to start the mission...")
        
        output = run_mission()
        
        status = "FAILED"
        stats = ""
        if "--- FINAL RESULTS ---" in output:
            parts = output.split("--- FINAL RESULTS ---")[-1].strip().split('\n')
            status = parts[0]
            stats = " | ".join(parts[1:3])
        
        result_entry = f"{test['name']} | {status} | {stats}"
        final_results.append(result_entry)

    print("\n" + "="*60)
    print("CORE CHALLENGE FINAL COMPARISON TABLE")
    print("="*60)
    for res in final_results:
        print(res)
    print("="*60)

if __name__ == "__main__":
    main()
