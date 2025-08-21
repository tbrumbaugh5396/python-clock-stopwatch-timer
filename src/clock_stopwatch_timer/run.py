#!/usr/bin/env python3
"""
Simple launcher script for the Clock, Timer & Stopwatch Application
"""

import sys
import subprocess
import os

def check_dependencies():
    """Check if required dependencies are installed"""
    missing_deps = []
    
    try:
        import wx
    except ImportError:
        missing_deps.append("wxPython")
    
    try:
        import pygame
    except ImportError:
        missing_deps.append("pygame")
    
    return missing_deps

def install_dependencies():
    """Install missing dependencies"""
    print("Installing required dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("Failed to install dependencies. Please install manually:")
        print("pip install wxPython pygame")
        return False

def main():
    """Main launcher function"""
    print("Clock, Timer & Stopwatch Application")
    print("====================================")
    
    # Check dependencies
    missing = check_dependencies()
    
    if missing:
        print(f"Missing dependencies: {', '.join(missing)}")
        response = input("Would you like to install them automatically? (y/n): ")
        
        if response.lower() in ['y', 'yes']:
            if not install_dependencies():
                return 1
        else:
            print("Please install the required dependencies and try again.")
            return 1
    
    # Launch the application
    print("Starting application...")
    try:
        import clock_app
        app = clock_app.ClockApp()
        app.MainLoop()
        return 0
    except Exception as e:
        print(f"Error starting application: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
