"""
Clock, Timer & Stopwatch Application

A comprehensive GUI application built with wxPython that provides:
- Clock with customizable alarms
- Timer with hundredths of seconds precision  
- Stopwatch with lap functionality
- Custom alarm sound support
"""

__version__ = "1.1.0"
__author__ = "Clock Timer Stopwatch"
__description__ = "Clock, Timer & Stopwatch Application with Alarm Sounds"

# Import main classes for easy access
from .clock_app import (
    ClockApp,
    MainFrame,
    ClockPanel,
    TimerPanel, 
    StopwatchPanel,
    AlarmSoundManager
)

# Define what gets imported with "from clock_stopwatch_timer import *"
__all__ = [
    "ClockApp",
    "MainFrame", 
    "ClockPanel",
    "TimerPanel",
    "StopwatchPanel", 
    "AlarmSoundManager",
    "main"
]

def main():
    """Main entry point for the application"""
    app = ClockApp()
    app.MainLoop()

def version():
    """Return version information"""
    return __version__
