# Clock, Timer & Stopwatch Application

A comprehensive GUI application built with wxPython that provides clock, timer, and stopwatch functionality with customizable alarm sounds.

## Features

### 🕐 Clock
- Real-time digital clock display
- Date display 
- Customizable alarm with time setting
- Sound selection for alarms
- Test alarm functionality

### ⏲️ Timer
- Countdown timer with hours, minutes, seconds, and hundredths of seconds
- High-precision timing with 0.01 second accuracy
- Start, pause, and reset functionality
- Alarm notification when timer reaches zero
- Customizable alarm sounds
- Visual time remaining display with hundredths precision (XX:XX:XX.XX)

### ⏱️ Stopwatch
- Precise timing with centisecond accuracy
- Start, stop, lap, and reset functionality
- Lap time recording with split times
- Optional sound notifications for laps
- Scrollable lap time history

### 🔊 Sound System
- Multiple built-in alarm sounds (Beep, Chime, Bell, Digital)
- Support for custom sound files (WAV, MP3, OGG)
- File browser for selecting custom sounds
- Test sound functionality
- Sound preview before setting

## Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Install Dependencies

1. Navigate to the project directory:
```bash
cd clock_stopwatch_timer
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install wxPython==4.2.1 pygame==2.5.2
```

## Usage

### Running the Application
```bash
python clock_app.py
```

### Using the Clock Tab
1. The current time and date are displayed automatically
2. Set an alarm time in HH:MM format (24-hour format)
3. Click "Set Alarm" to activate
4. Choose an alarm sound from the dropdown or browse for a custom file
5. Test the sound using the "Test Sound" button
6. The alarm will trigger when the current time matches the set alarm time

### Using the Timer Tab
1. Set the desired countdown time using the hours, minutes, seconds, and hundredths controls
2. Hundredths range from 0-99 (representing 0.00 to 0.99 seconds)
3. Select an alarm sound for when the timer finishes
4. Click "Start" to begin countdown
5. Use "Pause" to temporarily stop, then "Start" to resume
6. Click "Reset" to stop and clear the timer
7. The timer displays with hundredths precision (HH:MM:SS.HH)
8. The alarm will sound when the countdown reaches zero

### Using the Stopwatch Tab
1. Click "Start" to begin timing
2. Click "Lap" to record lap times while running
3. Click "Stop" to pause the stopwatch
4. Click "Reset" to clear all times and stop
5. Enable "Play sound on lap" for audio feedback on lap recording
6. View lap times and split times in the list below

### Sound File Support
The application supports the following audio formats:
- WAV (.wav)
- MP3 (.mp3) 
- OGG (.ogg)

To add custom sounds:
1. Click the "Browse..." button in any tab
2. Select an audio file from your computer
3. The custom sound will appear in the sound selection dropdown

## Keyboard Shortcuts
- Tab navigation between different tabs
- Enter key activates focused buttons
- Space bar can start/stop timers when buttons are focused

## Technical Details

### Architecture
- **MainFrame**: Main application window with tabbed interface
- **ClockPanel**: Handles clock display and alarm functionality
- **TimerPanel**: Manages countdown timer operations
- **StopwatchPanel**: Controls stopwatch timing and lap recording
- **AlarmSoundManager**: Centralized sound management and playback

### Threading
- Clock updates run on the main UI thread (1-second intervals)
- Timer countdown runs in a separate background thread
- Stopwatch timing uses high-frequency UI updates (10ms) for smooth display
- Sound playback is handled asynchronously

### Sound System
- Uses pygame.mixer for audio playback
- Supports looping alarms that continue until stopped
- Built-in tone generation for default sounds
- File format detection and error handling for custom sounds

## Troubleshooting

### Common Issues

**ImportError: No module named 'wx'**
- Install wxPython: `pip install wxPython`

**ImportError: No module named 'pygame'**
- Install pygame: `pip install pygame`

**Audio file won't play**
- Ensure the file format is supported (WAV, MP3, OGG)
- Check that the file path is accessible
- Verify the audio file is not corrupted

**Alarm doesn't sound**
- Check system volume settings
- Test the sound using the "Test Sound" button
- Ensure a sound is selected in the dropdown

**Timer/Stopwatch not starting**
- Ensure valid time values are entered for timer
- Check that the application has focus when using keyboard shortcuts

### Performance Notes
- The application uses minimal CPU when idle
- Stopwatch display updates consume more resources due to high refresh rate
- Large numbers of lap times may slow down the interface slightly

## System Requirements
- **Operating System**: Windows 7+, macOS 10.9+, Linux (most distributions)
- **Python**: 3.7 or higher
- **RAM**: 50MB minimum
- **Storage**: 10MB for application + space for custom sound files
- **Audio**: Sound card or audio output device for alarm functionality

## License
This project is open source and available under the MIT License.

## Contributing
Feel free to submit issues, feature requests, or pull requests to improve the application.

## Version History
- **v1.1.0**: Added hundredths of seconds precision to timer
  - Timer now supports 0.01 second accuracy
  - Enhanced display format (HH:MM:SS.HH)
  - Improved countdown precision with 10ms refresh rate
- **v1.0.0**: Initial release with clock, timer, and stopwatch functionality
  - Full alarm sound customization support
  - Cross-platform compatibility
