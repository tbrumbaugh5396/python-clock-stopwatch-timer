#!/usr/bin/env python3
"""
Clock, Timer, and Stopwatch Application with Alarm Sounds
Created with wxPython
"""

import wx
import os
import time
import threading
import pygame
from datetime import datetime, timedelta
import pkg_resources


class AlarmSoundManager:
    """Manages alarm sound selection and playback"""
    
    def __init__(self):
        pygame.mixer.init()
        self.current_sound = None
        self.custom_sound_path = None
        self.is_playing = False
        
        # Initialize default sounds using package resources
        self.default_sounds = {}
        sound_files = {
            "Beep": "beep.wav",
            "Chime": "chime.wav", 
            "Bell": "bell.wav",
            "Digital": "digital.wav"
        }
        
        for name, filename in sound_files.items():
            try:
                # Try to get the sound file from package resources
                sound_path = pkg_resources.resource_filename(__name__, f"sounds/{filename}")
                if os.path.exists(sound_path):
                    self.default_sounds[name] = sound_path
                else:
                    # Fallback: try relative path
                    fallback_path = os.path.join("sounds", filename)
                    if os.path.exists(fallback_path):
                        self.default_sounds[name] = fallback_path
            except:
                # If pkg_resources fails, try fallback paths
                fallback_paths = [
                    os.path.join("sounds", filename),
                    os.path.join("..", "sounds", filename),
                    os.path.join("..", "..", "sounds", filename)
                ]
                for path in fallback_paths:
                    if os.path.exists(path):
                        self.default_sounds[name] = path
                        break
        
    def get_available_sounds(self):
        """Get list of available sounds (default + custom)"""
        sounds = list(self.default_sounds.keys())
        if self.custom_sound_path:
            sounds.append(f"Custom: {os.path.basename(self.custom_sound_path)}")
        return sounds
    
    def set_sound(self, sound_name):
        """Set the current alarm sound"""
        self.current_sound = sound_name
        
    def set_custom_sound(self, file_path):
        """Set a custom sound file"""
        if os.path.exists(file_path):
            self.custom_sound_path = file_path
            return True
        return False
    
    def play_alarm(self):
        """Play the selected alarm sound"""
        if self.current_sound and self.current_sound.startswith("Custom:"):
            if self.custom_sound_path and os.path.exists(self.custom_sound_path):
                try:
                    pygame.mixer.music.load(self.custom_sound_path)
                    pygame.mixer.music.play(-1)  # Loop indefinitely
                    self.is_playing = True
                    return True
                except pygame.error:
                    return False
        elif self.current_sound in self.default_sounds:
            # Play default sound file
            sound_file = self.default_sounds[self.current_sound]
            if os.path.exists(sound_file):
                try:
                    pygame.mixer.music.load(sound_file)
                    pygame.mixer.music.play(-1)  # Loop indefinitely
                    self.is_playing = True
                    return True
                except pygame.error:
                    return False
            else:
                # Fallback to system beep
                self._play_system_beep()
                self.is_playing = True
                return True
        else:
            # Fallback to system beep for unknown sounds
            self._play_system_beep()
            self.is_playing = True
            return True
        return False
    
    def stop_alarm(self):
        """Stop the alarm sound"""
        pygame.mixer.music.stop()
        self.is_playing = False
        
    def toggle_test_sound(self):
        """Toggle test sound - play if stopped, stop if playing"""
        if self.is_playing:
            self.stop_alarm()
            return False  # Now stopped
        else:
            result = self.play_alarm()
            return result  # True if playing started
    
    def is_test_playing(self):
        """Check if test sound is currently playing"""
        # Also check if pygame mixer is actually playing
        if self.is_playing and not pygame.mixer.music.get_busy():
            self.is_playing = False
        return self.is_playing
        
    def _play_system_beep(self):
        """Play a simple system beep as fallback"""
        # Simple fallback - use system bell
        # This will work on most systems without additional dependencies
        import sys
        import subprocess
        
        try:
            # Try different system beep methods based on platform
            if sys.platform.startswith('darwin'):  # macOS
                subprocess.run(['afplay', '/System/Library/Sounds/Ping.aiff'], 
                             timeout=5, check=False)
            elif sys.platform.startswith('win'):  # Windows
                import winsound
                winsound.Beep(800, 500)  # 800Hz for 500ms
            else:  # Linux and others
                print("\a", end='', flush=True)  # System beep character
        except:
            # Ultimate fallback
            print("\a", end='', flush=True)  # System beep character


class ClockPanel(wx.Panel):
    """Panel for clock functionality with alarm"""
    
    def __init__(self, parent, sound_manager):
        super().__init__(parent)
        self.sound_manager = sound_manager
        self.alarm_time = None
        self.alarm_active = False
        self.alarm_thread = None
        
        self._create_ui()
        self._start_clock_timer()
        
    def _create_ui(self):
        """Create the clock UI"""
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # Current time display
        self.time_label = wx.StaticText(self, label="00:00:00", style=wx.ALIGN_CENTER)
        font = wx.Font(24, wx.FONTFAMILY_MODERN, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        self.time_label.SetFont(font)
        main_sizer.Add(self.time_label, 0, wx.EXPAND | wx.ALL, 10)
        
        # Date display
        self.date_label = wx.StaticText(self, label="", style=wx.ALIGN_CENTER)
        date_font = wx.Font(12, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)
        self.date_label.SetFont(date_font)
        main_sizer.Add(self.date_label, 0, wx.EXPAND | wx.ALL, 5)
        
        # Alarm section
        alarm_box = wx.StaticBox(self, label="Alarm")
        alarm_sizer = wx.StaticBoxSizer(alarm_box, wx.VERTICAL)
        
        # Alarm time setting
        time_sizer = wx.BoxSizer(wx.HORIZONTAL)
        time_sizer.Add(wx.StaticText(self, label="Set Alarm:"), 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        
        self.alarm_time_ctrl = wx.TextCtrl(self, value="07:00", style=wx.TE_CENTER)
        time_sizer.Add(self.alarm_time_ctrl, 0, wx.ALL, 5)
        
        self.set_alarm_btn = wx.Button(self, label="Set Alarm")
        self.set_alarm_btn.Bind(wx.EVT_BUTTON, self.on_set_alarm)
        time_sizer.Add(self.set_alarm_btn, 0, wx.ALL, 5)
        
        alarm_sizer.Add(time_sizer, 0, wx.EXPAND)
        
        # Alarm status
        self.alarm_status_label = wx.StaticText(self, label="No alarm set")
        alarm_sizer.Add(self.alarm_status_label, 0, wx.EXPAND | wx.ALL, 5)
        
        # Sound selection
        sound_sizer = wx.BoxSizer(wx.HORIZONTAL)
        sound_sizer.Add(wx.StaticText(self, label="Alarm Sound:"), 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        
        self.sound_choice = wx.Choice(self, choices=self.sound_manager.get_available_sounds())
        self.sound_choice.SetSelection(0)
        self.sound_choice.Bind(wx.EVT_CHOICE, self.on_sound_choice)
        sound_sizer.Add(self.sound_choice, 1, wx.EXPAND | wx.ALL, 5)
        
        self.browse_sound_btn = wx.Button(self, label="Browse...")
        self.browse_sound_btn.Bind(wx.EVT_BUTTON, self.on_browse_sound)
        sound_sizer.Add(self.browse_sound_btn, 0, wx.ALL, 5)
        
        alarm_sizer.Add(sound_sizer, 0, wx.EXPAND)
        
        # Test and stop buttons
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.test_sound_btn = wx.Button(self, label="Test Sound")
        self.test_sound_btn.Bind(wx.EVT_BUTTON, self.on_test_sound)
        button_sizer.Add(self.test_sound_btn, 0, wx.ALL, 5)
        
        self.stop_alarm_btn = wx.Button(self, label="Stop Alarm")
        self.stop_alarm_btn.Bind(wx.EVT_BUTTON, self.on_stop_alarm)
        button_sizer.Add(self.stop_alarm_btn, 0, wx.ALL, 5)
        
        alarm_sizer.Add(button_sizer, 0, wx.ALIGN_CENTER)
        
        main_sizer.Add(alarm_sizer, 0, wx.EXPAND | wx.ALL, 10)
        
        self.SetSizer(main_sizer)
        
    def _start_clock_timer(self):
        """Start the timer to update the clock display"""
        self.timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self.on_timer)
        self.timer.Start(1000)  # Update every second
        
    def on_timer(self, event):
        """Update the clock display"""
        now = datetime.now()
        self.time_label.SetLabel(now.strftime("%H:%M:%S"))
        self.date_label.SetLabel(now.strftime("%A, %B %d, %Y"))
        
        # Check if alarm should trigger
        if self.alarm_time and not self.alarm_active:
            current_time = now.strftime("%H:%M")
            if current_time == self.alarm_time:
                self.trigger_alarm()
    
    def on_set_alarm(self, event):
        """Set the alarm time"""
        alarm_text = self.alarm_time_ctrl.GetValue()
        try:
            # Validate time format
            datetime.strptime(alarm_text, "%H:%M")
            self.alarm_time = alarm_text
            self.alarm_status_label.SetLabel(f"Alarm set for {self.alarm_time}")
            self.alarm_active = False
        except ValueError:
            wx.MessageBox("Please enter time in HH:MM format", "Invalid Time", wx.OK | wx.ICON_ERROR)
            
    def on_sound_choice(self, event):
        """Handle sound selection"""
        selection = self.sound_choice.GetStringSelection()
        self.sound_manager.set_sound(selection)
        
    def on_browse_sound(self, event):
        """Browse for custom sound file"""
        wildcard = "Audio files (*.wav;*.mp3;*.ogg)|*.wav;*.mp3;*.ogg|All files (*.*)|*.*"
        with wx.FileDialog(self, "Choose an audio file", wildcard=wildcard,
                          style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST) as fileDialog:
            if fileDialog.ShowModal() == wx.ID_OK:
                pathname = fileDialog.GetPath()
                if self.sound_manager.set_custom_sound(pathname):
                    # Update choice control
                    self.sound_choice.Clear()
                    self.sound_choice.AppendItems(self.sound_manager.get_available_sounds())
                    self.sound_choice.SetSelection(len(self.sound_manager.get_available_sounds()) - 1)
                    self.sound_manager.set_sound(self.sound_choice.GetStringSelection())
                else:
                    wx.MessageBox("Could not load the selected audio file", "Error", wx.OK | wx.ICON_ERROR)
    
    def on_test_sound(self, event):
        """Toggle test sound - play/stop"""
        is_playing = self.sound_manager.toggle_test_sound()
        if is_playing:
            self.test_sound_btn.SetLabel("Stop Sound")
        else:
            self.test_sound_btn.SetLabel("Test Sound")
        
    def on_stop_alarm(self, event):
        """Stop the alarm"""
        self.sound_manager.stop_alarm()
        self.alarm_active = False
        # Reset test sound button text if it was playing
        self.test_sound_btn.SetLabel("Test Sound")
        
    def trigger_alarm(self):
        """Trigger the alarm"""
        self.alarm_active = True
        self.sound_manager.play_alarm()
        
        # Show alarm dialog
        wx.MessageBox("Alarm!", "Wake Up!", wx.OK | wx.ICON_INFORMATION)
        self.sound_manager.stop_alarm()
        self.alarm_active = False


class TimerPanel(wx.Panel):
    """Panel for timer/countdown functionality"""
    
    def __init__(self, parent, sound_manager):
        super().__init__(parent)
        self.sound_manager = sound_manager
        self.timer_thread = None
        self.timer_running = False
        self.time_remaining = 0.0
        
        self._create_ui()
        self._start_display_timer()
        
    def _create_ui(self):
        """Create the timer UI"""
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # Timer display
        self.timer_label = wx.StaticText(self, label="00:00:00.00", style=wx.ALIGN_CENTER)
        font = wx.Font(24, wx.FONTFAMILY_MODERN, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        self.timer_label.SetFont(font)
        main_sizer.Add(self.timer_label, 0, wx.EXPAND | wx.ALL, 10)
        
        # Time setting controls
        time_box = wx.StaticBox(self, label="Set Timer")
        time_sizer = wx.StaticBoxSizer(time_box, wx.HORIZONTAL)
        
        time_sizer.Add(wx.StaticText(self, label="Hours:"), 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        self.hours_spin = wx.SpinCtrl(self, value="0", min=0, max=23)
        time_sizer.Add(self.hours_spin, 0, wx.ALL, 5)
        
        time_sizer.Add(wx.StaticText(self, label="Minutes:"), 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        self.minutes_spin = wx.SpinCtrl(self, value="5", min=0, max=59)
        time_sizer.Add(self.minutes_spin, 0, wx.ALL, 5)
        
        time_sizer.Add(wx.StaticText(self, label="Seconds:"), 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        self.seconds_spin = wx.SpinCtrl(self, value="0", min=0, max=59)
        time_sizer.Add(self.seconds_spin, 0, wx.ALL, 5)
        
        time_sizer.Add(wx.StaticText(self, label="Hundredths:"), 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        self.hundredths_spin = wx.SpinCtrl(self, value="0", min=0, max=99)
        time_sizer.Add(self.hundredths_spin, 0, wx.ALL, 5)
        
        main_sizer.Add(time_sizer, 0, wx.EXPAND | wx.ALL, 10)
        
        # Control buttons
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        self.start_btn = wx.Button(self, label="Start")
        self.start_btn.Bind(wx.EVT_BUTTON, self.on_start)
        button_sizer.Add(self.start_btn, 0, wx.ALL, 5)
        
        self.pause_btn = wx.Button(self, label="Pause")
        self.pause_btn.Bind(wx.EVT_BUTTON, self.on_pause)
        self.pause_btn.Enable(False)
        button_sizer.Add(self.pause_btn, 0, wx.ALL, 5)
        
        self.reset_btn = wx.Button(self, label="Reset")
        self.reset_btn.Bind(wx.EVT_BUTTON, self.on_reset)
        button_sizer.Add(self.reset_btn, 0, wx.ALL, 5)
        
        main_sizer.Add(button_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 10)
        
        # Sound selection
        sound_box = wx.StaticBox(self, label="Timer Sound")
        sound_sizer = wx.StaticBoxSizer(sound_box, wx.VERTICAL)
        
        sound_choice_sizer = wx.BoxSizer(wx.HORIZONTAL)
        sound_choice_sizer.Add(wx.StaticText(self, label="Sound:"), 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        
        self.sound_choice = wx.Choice(self, choices=self.sound_manager.get_available_sounds())
        self.sound_choice.SetSelection(0)
        self.sound_choice.Bind(wx.EVT_CHOICE, self.on_sound_choice)
        sound_choice_sizer.Add(self.sound_choice, 1, wx.EXPAND | wx.ALL, 5)
        
        self.browse_sound_btn = wx.Button(self, label="Browse...")
        self.browse_sound_btn.Bind(wx.EVT_BUTTON, self.on_browse_sound)
        sound_choice_sizer.Add(self.browse_sound_btn, 0, wx.ALL, 5)
        
        sound_sizer.Add(sound_choice_sizer, 0, wx.EXPAND)
        
        # Test sound button
        self.test_sound_btn = wx.Button(self, label="Test Sound")
        self.test_sound_btn.Bind(wx.EVT_BUTTON, self.on_test_sound)
        sound_sizer.Add(self.test_sound_btn, 0, wx.ALIGN_CENTER | wx.ALL, 5)
        
        main_sizer.Add(sound_sizer, 0, wx.EXPAND | wx.ALL, 10)
        
        self.SetSizer(main_sizer)
        
    def _start_display_timer(self):
        """Start the timer to update the display"""
        self.display_timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self.on_display_timer)
        self.display_timer.Start(10)  # Update every 10ms for smooth hundredths display
        
    def on_display_timer(self, event):
        """Update the timer display"""
        if self.time_remaining > 0:
            total_seconds = self.time_remaining
            hours = int(total_seconds // 3600)
            minutes = int((total_seconds % 3600) // 60)
            seconds = int(total_seconds % 60)
            hundredths = int((total_seconds % 1) * 100)
            self.timer_label.SetLabel(f"{hours:02d}:{minutes:02d}:{seconds:02d}.{hundredths:02d}")
        else:
            self.timer_label.SetLabel("00:00:00.00")
            
    def on_start(self, event):
        """Start the timer"""
        if not self.timer_running:
            if self.time_remaining <= 0:
                # Set new time
                hours = self.hours_spin.GetValue()
                minutes = self.minutes_spin.GetValue()
                seconds = self.seconds_spin.GetValue()
                hundredths = self.hundredths_spin.GetValue()
                self.time_remaining = hours * 3600 + minutes * 60 + seconds + hundredths * 0.01
                
            if self.time_remaining > 0:
                self.timer_running = True
                self.start_btn.Enable(False)
                self.pause_btn.Enable(True)
                self._start_countdown()
                
    def on_pause(self, event):
        """Pause the timer"""
        self.timer_running = False
        self.start_btn.Enable(True)
        self.pause_btn.Enable(False)
        
    def on_reset(self, event):
        """Reset the timer"""
        self.timer_running = False
        self.time_remaining = 0.0
        self.start_btn.Enable(True)
        self.pause_btn.Enable(False)
        self.sound_manager.stop_alarm()
        # Reset test sound button text
        self.test_sound_btn.SetLabel("Test Sound")
        
    def _start_countdown(self):
        """Start the countdown in a separate thread"""
        self.timer_thread = threading.Thread(target=self._countdown_worker)
        self.timer_thread.daemon = True
        self.timer_thread.start()
        
    def _countdown_worker(self):
        """Worker function for countdown"""
        while self.timer_running and self.time_remaining > 0:
            time.sleep(0.01)  # Sleep for 10ms (1 hundredth of a second)
            if self.timer_running:
                self.time_remaining -= 0.01
                # Ensure we don't go negative due to floating point precision
                if self.time_remaining < 0:
                    self.time_remaining = 0
                
        if self.time_remaining <= 0 and self.timer_running:
            # Timer finished
            wx.CallAfter(self._timer_finished)
            
    def _timer_finished(self):
        """Handle timer completion"""
        self.timer_running = False
        self.start_btn.Enable(True)
        self.pause_btn.Enable(False)
        
        # Play alarm
        self.sound_manager.play_alarm()
        
        # Show completion dialog
        wx.MessageBox("Timer finished!", "Time's Up!", wx.OK | wx.ICON_INFORMATION)
        self.sound_manager.stop_alarm()
        
    def on_sound_choice(self, event):
        """Handle sound selection"""
        selection = self.sound_choice.GetStringSelection()
        self.sound_manager.set_sound(selection)
        
    def on_browse_sound(self, event):
        """Browse for custom sound file"""
        wildcard = "Audio files (*.wav;*.mp3;*.ogg)|*.wav;*.mp3;*.ogg|All files (*.*)|*.*"
        with wx.FileDialog(self, "Choose an audio file", wildcard=wildcard,
                          style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST) as fileDialog:
            if fileDialog.ShowModal() == wx.ID_OK:
                pathname = fileDialog.GetPath()
                if self.sound_manager.set_custom_sound(pathname):
                    # Update choice control
                    self.sound_choice.Clear()
                    self.sound_choice.AppendItems(self.sound_manager.get_available_sounds())
                    self.sound_choice.SetSelection(len(self.sound_manager.get_available_sounds()) - 1)
                    self.sound_manager.set_sound(self.sound_choice.GetStringSelection())
                else:
                    wx.MessageBox("Could not load the selected audio file", "Error", wx.OK | wx.ICON_ERROR)
    
    def on_test_sound(self, event):
        """Toggle test sound - play/stop"""
        is_playing = self.sound_manager.toggle_test_sound()
        if is_playing:
            self.test_sound_btn.SetLabel("Stop Sound")
        else:
            self.test_sound_btn.SetLabel("Test Sound")


class StopwatchPanel(wx.Panel):
    """Panel for stopwatch functionality"""
    
    def __init__(self, parent, sound_manager):
        super().__init__(parent)
        self.sound_manager = sound_manager
        self.stopwatch_running = False
        self.start_time = 0
        self.elapsed_time = 0
        self.lap_times = []
        
        self._create_ui()
        self._start_display_timer()
        
    def _create_ui(self):
        """Create the stopwatch UI"""
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        
        # Stopwatch display
        self.stopwatch_label = wx.StaticText(self, label="00:00:00.00", style=wx.ALIGN_CENTER)
        font = wx.Font(24, wx.FONTFAMILY_MODERN, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        self.stopwatch_label.SetFont(font)
        main_sizer.Add(self.stopwatch_label, 0, wx.EXPAND | wx.ALL, 10)
        
        # Control buttons
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        self.start_btn = wx.Button(self, label="Start")
        self.start_btn.Bind(wx.EVT_BUTTON, self.on_start)
        button_sizer.Add(self.start_btn, 0, wx.ALL, 5)
        
        self.stop_btn = wx.Button(self, label="Stop")
        self.stop_btn.Bind(wx.EVT_BUTTON, self.on_stop)
        self.stop_btn.Enable(False)
        button_sizer.Add(self.stop_btn, 0, wx.ALL, 5)
        
        self.lap_btn = wx.Button(self, label="Lap")
        self.lap_btn.Bind(wx.EVT_BUTTON, self.on_lap)
        self.lap_btn.Enable(False)
        button_sizer.Add(self.lap_btn, 0, wx.ALL, 5)
        
        self.reset_btn = wx.Button(self, label="Reset")
        self.reset_btn.Bind(wx.EVT_BUTTON, self.on_reset)
        button_sizer.Add(self.reset_btn, 0, wx.ALL, 5)
        
        main_sizer.Add(button_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 10)
        
        # Lap times list
        lap_box = wx.StaticBox(self, label="Lap Times")
        lap_sizer = wx.StaticBoxSizer(lap_box, wx.VERTICAL)
        
        self.lap_list = wx.ListCtrl(self, style=wx.LC_REPORT | wx.LC_SINGLE_SEL)
        self.lap_list.AppendColumn("Lap", width=60)
        self.lap_list.AppendColumn("Time", width=100)
        self.lap_list.AppendColumn("Split", width=100)
        
        lap_sizer.Add(self.lap_list, 1, wx.EXPAND | wx.ALL, 5)
        main_sizer.Add(lap_sizer, 1, wx.EXPAND | wx.ALL, 10)
        
        # Sound notification options
        sound_box = wx.StaticBox(self, label="Sound Notifications")
        sound_sizer = wx.StaticBoxSizer(sound_box, wx.VERTICAL)
        
        self.lap_sound_check = wx.CheckBox(self, label="Play sound on lap")
        sound_sizer.Add(self.lap_sound_check, 0, wx.ALL, 5)
        
        sound_choice_sizer = wx.BoxSizer(wx.HORIZONTAL)
        sound_choice_sizer.Add(wx.StaticText(self, label="Sound:"), 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        
        self.sound_choice = wx.Choice(self, choices=self.sound_manager.get_available_sounds())
        self.sound_choice.SetSelection(0)
        self.sound_choice.Bind(wx.EVT_CHOICE, self.on_sound_choice)
        sound_choice_sizer.Add(self.sound_choice, 1, wx.EXPAND | wx.ALL, 5)
        
        self.browse_sound_btn = wx.Button(self, label="Browse...")
        self.browse_sound_btn.Bind(wx.EVT_BUTTON, self.on_browse_sound)
        sound_choice_sizer.Add(self.browse_sound_btn, 0, wx.ALL, 5)
        
        sound_sizer.Add(sound_choice_sizer, 0, wx.EXPAND)
        
        self.test_sound_btn = wx.Button(self, label="Test Sound")
        self.test_sound_btn.Bind(wx.EVT_BUTTON, self.on_test_sound)
        sound_sizer.Add(self.test_sound_btn, 0, wx.ALIGN_CENTER | wx.ALL, 5)
        
        main_sizer.Add(sound_sizer, 0, wx.EXPAND | wx.ALL, 10)
        
        self.SetSizer(main_sizer)
        
    def _start_display_timer(self):
        """Start the timer to update the display"""
        self.display_timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self.on_display_timer)
        self.display_timer.Start(10)  # Update every 10ms for smooth display
        
    def on_display_timer(self, event):
        """Update the stopwatch display"""
        if self.stopwatch_running:
            current_time = time.time()
            total_elapsed = self.elapsed_time + (current_time - self.start_time)
        else:
            total_elapsed = self.elapsed_time
            
        minutes = int(total_elapsed // 60)
        seconds = int(total_elapsed % 60)
        centiseconds = int((total_elapsed % 1) * 100)
        
        self.stopwatch_label.SetLabel(f"{minutes:02d}:{seconds:02d}.{centiseconds:02d}")
        
    def on_start(self, event):
        """Start the stopwatch"""
        self.stopwatch_running = True
        self.start_time = time.time()
        
        self.start_btn.Enable(False)
        self.stop_btn.Enable(True)
        self.lap_btn.Enable(True)
        
    def on_stop(self, event):
        """Stop the stopwatch"""
        if self.stopwatch_running:
            current_time = time.time()
            self.elapsed_time += current_time - self.start_time
            
        self.stopwatch_running = False
        
        self.start_btn.Enable(True)
        self.stop_btn.Enable(False)
        self.lap_btn.Enable(False)
        
    def on_lap(self, event):
        """Record a lap time"""
        if self.stopwatch_running:
            current_time = time.time()
            total_elapsed = self.elapsed_time + (current_time - self.start_time)
            
            lap_number = len(self.lap_times) + 1
            
            # Calculate split time (time since last lap)
            if self.lap_times:
                split_time = total_elapsed - self.lap_times[-1]
            else:
                split_time = total_elapsed
                
            self.lap_times.append(total_elapsed)
            
            # Format times for display
            total_minutes = int(total_elapsed // 60)
            total_seconds = int(total_elapsed % 60)
            total_centis = int((total_elapsed % 1) * 100)
            total_time_str = f"{total_minutes:02d}:{total_seconds:02d}.{total_centis:02d}"
            
            split_minutes = int(split_time // 60)
            split_seconds = int(split_time % 60)
            split_centis = int((split_time % 1) * 100)
            split_time_str = f"{split_minutes:02d}:{split_seconds:02d}.{split_centis:02d}"
            
            # Add to lap list
            index = self.lap_list.InsertItem(0, str(lap_number))
            self.lap_list.SetItem(index, 1, total_time_str)
            self.lap_list.SetItem(index, 2, split_time_str)
            
            # Play sound if enabled
            if self.lap_sound_check.GetValue():
                self.sound_manager.play_alarm()
                # Stop after brief play
                wx.CallLater(500, self.sound_manager.stop_alarm)
        
    def on_reset(self, event):
        """Reset the stopwatch"""
        self.stopwatch_running = False
        self.elapsed_time = 0
        self.lap_times = []
        
        self.start_btn.Enable(True)
        self.stop_btn.Enable(False)
        self.lap_btn.Enable(False)
        
        # Clear lap list
        self.lap_list.DeleteAllItems()
        
        self.sound_manager.stop_alarm()
        # Reset test sound button text
        self.test_sound_btn.SetLabel("Test Sound")
        
    def on_sound_choice(self, event):
        """Handle sound selection"""
        selection = self.sound_choice.GetStringSelection()
        self.sound_manager.set_sound(selection)
        
    def on_browse_sound(self, event):
        """Browse for custom sound file"""
        wildcard = "Audio files (*.wav;*.mp3;*.ogg)|*.wav;*.mp3;*.ogg|All files (*.*)|*.*"
        with wx.FileDialog(self, "Choose an audio file", wildcard=wildcard,
                          style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST) as fileDialog:
            if fileDialog.ShowModal() == wx.ID_OK:
                pathname = fileDialog.GetPath()
                if self.sound_manager.set_custom_sound(pathname):
                    # Update choice control
                    self.sound_choice.Clear()
                    self.sound_choice.AppendItems(self.sound_manager.get_available_sounds())
                    self.sound_choice.SetSelection(len(self.sound_manager.get_available_sounds()) - 1)
                    self.sound_manager.set_sound(self.sound_choice.GetStringSelection())
                else:
                    wx.MessageBox("Could not load the selected audio file", "Error", wx.OK | wx.ICON_ERROR)
    
    def on_test_sound(self, event):
        """Toggle test sound - play/stop"""
        is_playing = self.sound_manager.toggle_test_sound()
        if is_playing:
            self.test_sound_btn.SetLabel("Stop Sound")
            # For stopwatch, we can still auto-stop after a brief play for lap sounds
            # But let it be manually toggleable too
        else:
            self.test_sound_btn.SetLabel("Test Sound")


class MainFrame(wx.Frame):
    """Main application frame"""
    
    def __init__(self):
        super().__init__(None, title="Clock, Timer & Stopwatch", size=(500, 600))
        
        # Initialize sound manager
        self.sound_manager = AlarmSoundManager()
        
        self._create_ui()
        self._center_on_screen()
        
    def _create_ui(self):
        """Create the main UI"""
        # Create notebook for tabs
        self.notebook = wx.Notebook(self)
        
        # Create panels
        self.clock_panel = ClockPanel(self.notebook, self.sound_manager)
        self.timer_panel = TimerPanel(self.notebook, self.sound_manager)
        self.stopwatch_panel = StopwatchPanel(self.notebook, self.sound_manager)
        
        # Add tabs
        self.notebook.AddPage(self.clock_panel, "Clock")
        self.notebook.AddPage(self.timer_panel, "Timer")
        self.notebook.AddPage(self.stopwatch_panel, "Stopwatch")
        
        # Main sizer
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(self.notebook, 1, wx.EXPAND)
        self.SetSizer(sizer)
        
        # Bind close event
        self.Bind(wx.EVT_CLOSE, self.on_close)
        
    def _center_on_screen(self):
        """Center the window on screen"""
        self.Center()
        
    def on_close(self, event):
        """Handle window close"""
        # Stop any playing sounds
        self.sound_manager.stop_alarm()
        event.Skip()


class ClockApp(wx.App):
    """Main application class"""
    
    def OnInit(self):
        frame = MainFrame()
        frame.Show()
        return True


if __name__ == "__main__":
    app = ClockApp()
    app.MainLoop()
