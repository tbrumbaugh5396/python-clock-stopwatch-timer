#!/usr/bin/env python3
"""
Generate basic default sound files for the Clock application
"""

import os
import wave
import struct
import math

def generate_tone(frequency, duration, sample_rate=22050, amplitude=0.5):
    """Generate a sine wave tone"""
    frames = int(duration * sample_rate)
    wav_data = []
    
    for i in range(frames):
        # Generate sine wave
        value = int(amplitude * 32767 * math.sin(2 * math.pi * frequency * i / sample_rate))
        wav_data.append(struct.pack('<h', value))
    
    return b''.join(wav_data)

def create_beep_sound(filename, frequency=1000, duration=1.0):
    """Create a simple beep sound"""
    wav_data = generate_tone(frequency, duration)
    
    with wave.open(filename, 'wb') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(22050)  # 22.05 kHz
        wav_file.writeframes(wav_data)

def create_chime_sound(filename):
    """Create a chime sound with multiple tones"""
    sample_rate = 22050
    duration = 2.0
    
    # Chime frequencies (like a doorbell)
    frequencies = [523, 659, 784]  # C, E, G notes
    tone_duration = 0.7
    
    # Generate combined tones
    frames = int(duration * sample_rate)
    wav_data = []
    
    for i in range(frames):
        value = 0
        time_pos = i / sample_rate
        
        # Add each frequency with fade in/out
        for j, freq in enumerate(frequencies):
            start_time = j * 0.3
            if start_time <= time_pos <= start_time + tone_duration:
                # Fade envelope
                fade_time = time_pos - start_time
                if fade_time < 0.1:
                    amplitude = fade_time / 0.1
                elif fade_time > tone_duration - 0.1:
                    amplitude = (tone_duration - fade_time) / 0.1
                else:
                    amplitude = 1.0
                
                value += amplitude * 0.3 * math.sin(2 * math.pi * freq * time_pos)
        
        # Convert to 16-bit integer
        value = int(value * 32767)
        value = max(-32767, min(32767, value))  # Clamp
        wav_data.append(struct.pack('<h', value))
    
    with wave.open(filename, 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(b''.join(wav_data))

def create_bell_sound(filename):
    """Create a bell sound with harmonics"""
    sample_rate = 22050
    duration = 2.5
    base_freq = 800
    
    frames = int(duration * sample_rate)
    wav_data = []
    
    for i in range(frames):
        time_pos = i / sample_rate
        
        # Bell has multiple harmonics with decay
        decay = math.exp(-time_pos * 2)  # Exponential decay
        
        value = 0
        # Fundamental and harmonics
        harmonics = [1.0, 0.5, 0.3, 0.2, 0.1]
        for h, amplitude in enumerate(harmonics):
            freq = base_freq * (h + 1)
            value += amplitude * decay * math.sin(2 * math.pi * freq * time_pos)
        
        # Convert to 16-bit
        value = int(value * 0.3 * 32767)
        value = max(-32767, min(32767, value))
        wav_data.append(struct.pack('<h', value))
    
    with wave.open(filename, 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(b''.join(wav_data))

def create_digital_sound(filename):
    """Create a digital/electronic sound"""
    sample_rate = 22050
    duration = 1.5
    
    frames = int(duration * sample_rate)
    wav_data = []
    
    for i in range(frames):
        time_pos = i / sample_rate
        
        # Create digital beep pattern
        if time_pos < 0.3:
            # First beep
            freq = 600
            amplitude = 0.5
        elif 0.4 < time_pos < 0.7:
            # Second beep
            freq = 600
            amplitude = 0.5
        elif 0.8 < time_pos < 1.1:
            # Third beep
            freq = 600
            amplitude = 0.5
        else:
            amplitude = 0
            freq = 600
        
        # Square wave for digital effect
        if amplitude > 0:
            if math.sin(2 * math.pi * freq * time_pos) > 0:
                value = amplitude
            else:
                value = -amplitude
        else:
            value = 0
        
        # Smooth the edges a bit
        value = int(value * 32767 * 0.7)
        wav_data.append(struct.pack('<h', value))
    
    with wave.open(filename, 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(b''.join(wav_data))

def main():
    """Generate all default sound files"""
    sounds_dir = "sounds"
    
    # Create sounds directory
    if not os.path.exists(sounds_dir):
        os.makedirs(sounds_dir)
        print(f"Created {sounds_dir} directory")
    
    print("Generating default sound files...")
    
    # Generate sound files
    sounds = [
        ("beep.wav", create_beep_sound, 1000, 1.0),
        ("chime.wav", create_chime_sound),
        ("bell.wav", create_bell_sound),
        ("digital.wav", create_digital_sound)
    ]
    
    for sound_info in sounds:
        filename = os.path.join(sounds_dir, sound_info[0])
        create_func = sound_info[1]
        
        try:
            if len(sound_info) > 2:
                # Has additional parameters
                create_func(filename, *sound_info[2:])
            else:
                create_func(filename)
            print(f"Created {filename}")
        except Exception as e:
            print(f"Error creating {filename}: {e}")
    
    print("Sound generation complete!")
    print(f"Sound files saved in the '{sounds_dir}' directory")

if __name__ == "__main__":
    main()
