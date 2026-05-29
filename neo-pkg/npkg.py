#!/usr/bin/env python3
import sys
import urllib.request
import json
import subprocess
import os
import shutil

AUR_RPC_URL = "https://aur.archlinux.org/rpc/?v=5&type="

def search_aur(package_name):
    """🔍 -Ss: Searches the AUR for matching packages."""
    print(f"  Searching AUR for '{package_name}'...")
    url = f"{AUR_RPC_URL}search&arg={package_name}"
    
    try:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())
            results = data.get("results", [])
            
            if not results:
                print("󰈖  No packages found.")
                return
            
            print(f"\n󰏖  Found {len(results)} packages:")
            for i, pkg in enumerate(results[:10], 1):
                print(f" 󰪞  [{i}] {pkg['Name']} 󰇝  v{pkg['Version']}")
                print(f"    󰠮  {pkg.get('Description', 'No description available.')}\n")
    except Exception as e:
        print(f"󰅚  Error communicating with AUR: {e}")

def install_aur(package_name):
    """󰏖  -S: Clones an AUR package and installs it via makepkg."""
    clone_url = f"https://aur.archlinux.org/{package_name}.git"
    print(f"󰏖  Attempting to install '{package_name}'...")
    
    if os.path.exists(package_name):
        print(f"  Directory '{package_name}' already exists. Using existing files.")
    else:
        print(f"  Cloning build files from AUR...")
        result = subprocess.run(["git", "clone", clone_url])
        if result.returncode != 0:
            print("󰅚  Failed to clone package. Make sure the name is correct.")
            return

    try:
        current_dir = os.getcwd()
        os.chdir(package_name)
        print("🛠️  Building and installing package (requires sudo)...")
        # -s syncs dependencies via pacman, -i installs it when done
        subprocess.run(["makepkg", "-si"], check=True)
        print(f"󰄬  Successfully installed {package_name}!")
        os.chdir(current_dir)
    except subprocess.CalledProcessError:
        print("󰅚  Installation failed during compile/install phase.")
    except Exception as e:
        print(f"󰅚  An error occurred: {e}")

def sync_system():
    """󰚰  -Syu: Syncs core system repositories and upgrades via pacman."""
    print("󰚰  Syncing repositories and upgrading system packages...")
    try:
        # Passes the task to the native pacman manager
        subprocess.run(["sudo", "pacman", "-Syu"], check=True)
        print("󰄬  System sync and upgrade complete.")
    except subprocess.CalledProcessError:
        print("󰅚  System sync failed.")

def clear_cache():
    """󰃢  -Scc: Cleans up the build folder cache and runs pacman cleaner."""
    print("󰃢  Cleaning package cache...")
    
    # 1. Clean pacman cache
    try:
        subprocess.run(["sudo", "pacman", "-Scc"], check=True)
    except subprocess.CalledProcessError:
        print("  Pacman cache cleaning skipped or failed.")

    # 2. Clean local built directories in the current folder
    cwd = os.getcwd()
    items = os.listdir(cwd)
    deleted_count = 0
    
    for item in items:
        # Check if the folder contains a PKGBUILD file (meaning it's an AUR package folder)
        item_path = os.path.join(cwd, item)
        if os.path.isdir(item_path) and os.path.exists(os.path.join(item_path, "PKGBUILD")):
            print(f" 󰇖  Removing cached build folder: {item}")
            shutil.rmtree(item_path)
            deleted_count += 1
            
    print(f"󰄬  Cache clear completed. Removed {deleted_count} local build directories.")

def print_help():
    print("""
󰘧  neo-pkg — Minimal AUR Package Manager (MIT License)

Usage:
  npkg -Ss  [query]    󰍉 Search for a package
  npkg -S   [package]  󰏖 Install a package
  npkg -Syu            󰚰 Sync and update system
  npkg -Scc            󰃢 Clear caches
    """)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print_help()
        sys.exit(1)
        
    operation = sys.argv[1]
    
    if operation == "-Ss" and len(sys.argv) > 2:
        search_aur(sys.argv[2])
    elif operation == "-S" and len(sys.argv) > 2:
        install_aur(sys.argv[2])
    elif operation == "-Syu":
        sync_system()
    elif operation == "-Scc":
        clear_cache()
    else:
        print_help()