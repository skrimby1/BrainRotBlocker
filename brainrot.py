#!/usr/bin/env python3

import os
import sys
import json
import time
import subprocess
from pathlib import Path

# Constants
CONFIG_DIR_NAME = ".config/brainrot"
STATE_FILE_NAME = "state.json"
HOSTS_FILE = "/etc/hosts"
# 24 hours in seconds = 86400
UNBLOCK_DELAY = 86400

def check_root():
    if os.geteuid() != 0:
        print("Error: This script must be run as root (use sudo).")
        sys.exit(1)

def get_real_user_home():
    sudo_user = os.environ.get('SUDO_USER')
    if sudo_user:
        try:
            # Get home directory of the sudo user
            result = subprocess.run(['getent', 'passwd', sudo_user], capture_output=True, text=True, check=True)
            return Path(result.stdout.split(':')[5])
        except subprocess.CalledProcessError:
            pass
    return Path.home()

def get_state_file_path():
    home = get_real_user_home()
    return home / CONFIG_DIR_NAME / STATE_FILE_NAME

def setup():
    state_file = get_state_file_path()
    state_file.parent.mkdir(parents=True, exist_ok=True)
    
    if not state_file.exists():
        save_state({})

def load_state():
    state_file = get_state_file_path()
    try:
        with open(state_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_state(state):
    state_file = get_state_file_path()
    with open(state_file, 'w') as f:
        json.dump(state, f, indent=4)

def unlock_hosts():
    subprocess.run(['chattr', '-i', HOSTS_FILE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def lock_hosts():
    subprocess.run(['chattr', '+i', HOSTS_FILE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def add_to_hosts(domain):
    unlock_hosts()
    try:
        with open(HOSTS_FILE, 'a') as f:
            f.write(f"\n127.0.0.1 {domain} #brainrot\n")
            f.write(f"127.0.0.1 www.{domain} #brainrot\n")
    finally:
        lock_hosts()

def remove_from_hosts(domain):
    unlock_hosts()
    try:
        with open(HOSTS_FILE, 'r') as f:
            lines = f.readlines()
        
        with open(HOSTS_FILE, 'w') as f:
            for line in lines:
                if f" {domain} #brainrot" not in line and f" www.{domain} #brainrot" not in line:
                    f.write(line)
    finally:
        lock_hosts()

def block_site():
    domain = input("Enter domain to block (e.g., twitter.com): ").strip().lower()
    if not domain:
        print("Invalid domain.")
        return

    state = load_state()
    if domain in state:
        if state[domain] == 0:
            print(f"{domain} is already blocked.")
        else:
            print(f"{domain} is currently pending unblock.")
        return

    add_to_hosts(domain)
    state[domain] = 0 # 0 means blocked, >0 means timestamp of unblock request
    save_state(state)
    print(f"Successfully blocked {domain}.")

def request_unblock():
    domain = input("Enter domain to unblock: ").strip().lower()
    state = load_state()
    
    if domain not in state:
        print(f"{domain} is not currently blocked by BrainrotBlocker.")
        return

    request_time = state[domain]
    current_time = time.time()

    if request_time == 0:
        # Initial request
        state[domain] = current_time
        save_state(state)
        print(f"Unblock request logged for {domain}. You must wait 24 hours.")
    else:
        # Check timer
        time_elapsed = current_time - request_time
        if time_elapsed >= UNBLOCK_DELAY:
            remove_from_hosts(domain)
            del state[domain]
            save_state(state)
            print(f"Successfully unblocked {domain}.")
        else:
            remaining = int(UNBLOCK_DELAY - time_elapsed)
            hours, remainder = divmod(remaining, 3600)
            minutes, seconds = divmod(remainder, 60)
            print(f"Timer still active. Wait {hours}h {minutes}m {seconds}s before unblocking.")

def show_status():
    state = load_state()
    if not state:
        print("No sites are currently blocked.")
        return
        
    print("\n--- Status ---")
    current_time = time.time()
    for domain, request_time in state.items():
        if request_time == 0:
            print(f"- {domain}: Blocked")
        else:
            time_elapsed = current_time - request_time
            if time_elapsed >= UNBLOCK_DELAY:
                print(f"- {domain}: Ready to unblock (Select option 2 again)")
            else:
                remaining = int(UNBLOCK_DELAY - time_elapsed)
                hours, remainder = divmod(remaining, 3600)
                minutes, seconds = divmod(remainder, 60)
                print(f"- {domain}: Unblock pending ({hours}h {minutes}m {seconds}s remaining)")
    print("--------------")

def main():
    check_root()
    setup()
    
    while True:
        print("\n--- BrainrotBlocker Menu ---")
        print("1. Block a site")
        print("2. Request Unblock")
        print("3. Status")
        print("4. Quit")
        
        choice = input("Select an option (1-4): ").strip()
        
        if choice == '1':
            block_site()
        elif choice == '2':
            request_unblock()
        elif choice == '3':
            show_status()
        elif choice == '4':
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please select 1-4.")

if __name__ == "__main__":
    main()
