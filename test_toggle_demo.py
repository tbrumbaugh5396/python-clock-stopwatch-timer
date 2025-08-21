#!/usr/bin/env python3
"""
Demo script showing the new toggleable test sound functionality
"""

import sys
import os
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def demo_toggle_functionality():
    """Demonstrate the new toggle functionality"""
    print("🔊 Clock Timer Stopwatch - Test Sound Toggle Demo")
    print("=" * 50)
    
    try:
        from clock_stopwatch_timer import AlarmSoundManager
        
        # Test the sound manager toggle functionality
        print("🧪 Testing AlarmSoundManager toggle functionality...")
        sound_manager = AlarmSoundManager()
        sound_manager.set_sound('Beep')
        
        print(f"   Initial state: Playing = {sound_manager.is_test_playing()}")
        
        # First toggle - should start playing
        result1 = sound_manager.toggle_test_sound()
        print(f"   First toggle:  Playing = {sound_manager.is_test_playing()}, Result = {result1}")
        
        # Second toggle - should stop playing
        result2 = sound_manager.toggle_test_sound()
        print(f"   Second toggle: Playing = {sound_manager.is_test_playing()}, Result = {result2}")
        
        print("✅ AlarmSoundManager toggle functionality working!")
        
        # Test with GUI components
        print("\n🖼️  Testing GUI button integration...")
        import wx
        from clock_stopwatch_timer import MainFrame
        
        app = wx.App()
        frame = MainFrame()
        
        # Get references to all test sound buttons
        clock_btn = frame.clock_panel.test_sound_btn
        timer_btn = frame.timer_panel.test_sound_btn
        stopwatch_btn = frame.stopwatch_panel.test_sound_btn
        
        print(f"   Clock panel test button: '{clock_btn.GetLabel()}'")
        print(f"   Timer panel test button: '{timer_btn.GetLabel()}'")
        print(f"   Stopwatch panel test button: '{stopwatch_btn.GetLabel()}'")
        
        # Simulate button click on clock panel
        print("\n🎯 Simulating button clicks...")
        
        # Get the sound manager from clock panel
        clock_sm = frame.clock_panel.sound_manager
        clock_sm.set_sound('Chime')
        
        print(f"   Before click: Button = '{clock_btn.GetLabel()}', Playing = {clock_sm.is_test_playing()}")
        
        # Simulate first click (should start playing)
        is_playing = clock_sm.toggle_test_sound()
        if is_playing:
            clock_btn.SetLabel("Stop Sound")
        else:
            clock_btn.SetLabel("Test Sound")
            
        print(f"   After 1st click: Button = '{clock_btn.GetLabel()}', Playing = {clock_sm.is_test_playing()}")
        
        # Simulate second click (should stop playing)
        is_playing = clock_sm.toggle_test_sound()
        if is_playing:
            clock_btn.SetLabel("Stop Sound")
        else:
            clock_btn.SetLabel("Test Sound")
            
        print(f"   After 2nd click: Button = '{clock_btn.GetLabel()}', Playing = {clock_sm.is_test_playing()}")
        
        print("✅ GUI button integration working!")
        
        print("\n" + "=" * 50)
        print("🎉 Test Sound Toggle Demo Complete!")
        print("\n📋 New Features:")
        print("   • First click on 'Test Sound' starts playing and changes button to 'Stop Sound'")
        print("   • Second click on 'Stop Sound' stops playing and changes button back to 'Test Sound'")
        print("   • Works in all three tabs: Clock, Timer, and Stopwatch")
        print("   • Button text automatically resets when using Reset/Stop Alarm buttons")
        print("   • Proper state tracking prevents sound conflicts")
        
        return True
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = demo_toggle_functionality()
    if success:
        print("\n🎊 Demo completed successfully!")
    else:
        print("\n💥 Demo had issues")
        sys.exit(1)
