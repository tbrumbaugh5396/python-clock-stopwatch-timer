#!/usr/bin/env python3
"""
Entry point for running the Clock, Timer & Stopwatch application as a module.

Usage:
    python -m clock_stopwatch_timer
"""

import sys
import os

def main():
    """Main entry point when running as a module"""
    try:
        from . import main as app_main
        app_main()
    except ImportError:
        # Fallback if running directly
        import clock_app
        app = clock_app.ClockApp()
        app.MainLoop()

if __name__ == "__main__":
    main()
