#!/usr/bin/env python3
"""
Create macOS Application Bundle for Clock, Timer & Stopwatch
Generates a complete .app bundle that can be double-clicked to launch
"""

import os
import shutil
import stat
import plistlib
from pathlib import Path
import sys


def create_app_bundle():
    """Create a complete macOS application bundle"""

    app_name = "Clock Timer Stopwatch"
    bundle_name = f"{app_name}.app"

    # Remove existing bundle if it exists
    if os.path.exists(bundle_name):
        shutil.rmtree(bundle_name)

    # Create bundle directory structure
    bundle_path = Path(bundle_name)
    contents_path = bundle_path / "Contents"
    macos_path = contents_path / "MacOS"
    resources_path = contents_path / "Resources"

    # Create directories
    macos_path.mkdir(parents=True, exist_ok=True)
    resources_path.mkdir(parents=True, exist_ok=True)

    # Copy application package into Resources
    root = Path.cwd()
    
    # Copy the entire src directory (contains the package)
    src_dir = root / "src"
    if src_dir.exists():
        shutil.copytree(src_dir, resources_path / "src")
        print("✓ Copied source package")
    else:
        print("⚠️  src directory not found; the app may not launch.")

    # Copy support files
    support_files = [
        "requirements.txt", 
        "README.md",
        "setup.py"
    ]
    
    for file in support_files:
        file_path = root / file
        if file_path.exists():
            shutil.copy2(file_path, resources_path)

    # Copy sounds directory
    sounds_src = root / "sounds"
    if sounds_src.exists():
        shutil.copytree(sounds_src, resources_path / "sounds")
    else:
        print("⚠️  sounds directory not found; default sounds won't be available.")

    # Copy icons
    icons_src = root / "icons"
    if icons_src.exists():
        shutil.copytree(icons_src, resources_path / "icons")

    # Use the current Python interpreter for the shebang so Finder can launch it
    python_exec = sys.executable
    if not python_exec:
        python_exec = "/usr/bin/env python3"

    # Create the main executable launcher script (Python)
    launcher_body = """import sys
import os
import subprocess

# Paths inside the .app bundle
app_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
resources_path = os.path.join(app_path, "Resources")
src_path = os.path.join(resources_path, "src")

# Add src to Python path so we can import the package
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Change to Resources so relative files (sounds, icons) resolve
os.chdir(resources_path)

def check_dependencies():
    \"\"\"Check if required dependencies are available\"\"\"
    try:
        import wx
        import pygame
        return True
    except ImportError as e:
        return False, str(e)

def install_dependencies():
    \"\"\"Try to install dependencies\"\"\"
    try:
        requirements_file = os.path.join(resources_path, "requirements.txt")
        if os.path.exists(requirements_file):
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file])
            return True
    except Exception:
        pass
    return False

def show_error_dialog(message):
    \"\"\"Show error dialog using system tools\"\"\"
    try:
        # Try to use osascript for native dialog
        subprocess.run([
            "osascript", "-e", 
            f'display dialog "{message}" with title "Clock Timer Stopwatch" buttons {{"OK"}} default button "OK" with icon stop'
        ])
    except Exception:
        # Fallback: print to console
        print(f"Error: {message}")

def show_install_dialog():
    \"\"\"Show installation dialog\"\"\"
    try:
        result = subprocess.run([
            "osascript", "-e", 
            'display dialog "Clock Timer Stopwatch requires wxPython and pygame.\\n\\nWould you like to install them?" with title "Install Dependencies" buttons {"Cancel", "Install"} default button "Install" with icon note'
        ], capture_output=True, text=True)
        return "Install" in result.stdout
    except Exception:
        return False

try:
    # Check dependencies first
    deps_ok = check_dependencies()
    if not deps_ok:
        if isinstance(deps_ok, tuple):
            error_msg = f"Missing dependencies: {deps_ok[1]}"
        else:
            error_msg = "Missing dependencies: wxPython and pygame required"
        
        # Ask user if they want to install
        if show_install_dialog():
            if install_dependencies():
                # Check again after installation
                deps_ok = check_dependencies()
            else:
                show_error_dialog("Failed to install dependencies.\\nPlease install manually:\\npip install wxPython pygame")
                sys.exit(1)
        else:
            show_error_dialog("Dependencies required.\\nPlease install:\\npip install wxPython pygame")
            sys.exit(1)
        
        if not deps_ok:
            show_error_dialog("Please install dependencies:\\npip install wxPython pygame")
            sys.exit(1)
    
    # Import and run the main application from the package
    from clock_stopwatch_timer import main
    main()
    
except Exception as e:
    error_msg = f"Failed to start Clock Timer Stopwatch:\\n{str(e)}"
    show_error_dialog(error_msg)
    
    # Also write to a log file for debugging
    try:
        with open(os.path.join(resources_path, "launch_error.log"), "a") as f:
            import traceback
            f.write(f"Launch error: {e}\\n")
            f.write(traceback.format_exc())
            f.write("\\n" + "="*50 + "\\n")
    except Exception:
        pass
"""
    launcher_script = f"#!{python_exec}\n" + launcher_body

    # Write the launcher script
    launcher_path = macos_path / "ClockTimerStopwatch"
    with open(launcher_path, 'w') as f:
        f.write(launcher_script)

    # Make the launcher executable
    st = os.stat(launcher_path)
    os.chmod(launcher_path, st.st_mode | stat.S_IEXEC)

    # Create Info.plist
    plist_data = {
        'CFBundleName': app_name,
        'CFBundleDisplayName': app_name,
        'CFBundleIdentifier': 'com.clockapp.timer.stopwatch',
        'CFBundleVersion': '1.1.0',
        'CFBundleShortVersionString': '1.1.0',
        'CFBundleExecutable': 'ClockTimerStopwatch',
        'CFBundleIconFile': 'clock_app_icon.icns',
        'CFBundlePackageType': 'APPL',
        'CFBundleSignature': '????',
        'LSMinimumSystemVersion': '10.13.0',
        'NSHighResolutionCapable': True,
        'NSSupportsAutomaticGraphicsSwitching': True,
        'NSRequiresAquaSystemAppearance': False,
        'LSApplicationCategoryType': 'public.app-category.utilities',
        'CFBundleInfoDictionaryVersion': '6.0',
        'LSHasLocalizedDisplayName': False,
        'NSHumanReadableCopyright': 'Copyright © 2024 Clock Timer Stopwatch. All rights reserved.',
        'CFBundleGetInfoString': 'Clock Timer Stopwatch v1.1.0, © 2024',
        'CFBundleLongVersionString': '1.1.0',
        'NSAppTransportSecurity': {
            'NSAllowsArbitraryLoads': False
        }
    }

    # Write Info.plist
    with open(contents_path / "Info.plist", 'wb') as f:
        plistlib.dump(plist_data, f)

    # Convert PNG icon to ICNS if possible
    create_icns_icon(resources_path)

    print(f"✅ Created {bundle_name}")
    print(f"📁 Bundle location: {os.path.abspath(bundle_name)}")
    print(f"🚀 Double-click {bundle_name} to launch the application")
    print(f"📋 You can drag {bundle_name} to Applications folder or Dock")

    return bundle_name


def create_icns_icon(resources_path):
    """Create ICNS icon file from PNG icons"""

    icons_dir = resources_path / "icons"
    if not icons_dir.exists():
        print("⚠️  Icons directory not found, using default icon")
        return

    # Try to use iconutil (macOS built-in tool)
    try:
        import subprocess

        # Create iconset directory
        iconset_dir = resources_path / "clock_app_icon.iconset"
        iconset_dir.mkdir(exist_ok=True)

        # Icon size mappings for macOS
        icon_mappings = {
            'icon_16x16.png': 'clock_app_icon_16x16.png',
            'icon_16x16@2x.png': 'clock_app_icon_32x32.png',
            'icon_32x32.png': 'clock_app_icon_32x32.png',
            'icon_32x32@2x.png': 'clock_app_icon_64x64.png',
            'icon_128x128.png': 'clock_app_icon_128x128.png',
            'icon_128x128@2x.png': 'clock_app_icon_256x256.png',
            'icon_256x256.png': 'clock_app_icon_256x256.png',
            'icon_256x256@2x.png': 'clock_app_icon_512x512.png',
            'icon_512x512.png': 'clock_app_icon_512x512.png',
            'icon_512x512@2x.png': 'clock_app_icon_1024x1024.png'
        }

        # Copy icons with correct names
        for iconset_name, source_name in icon_mappings.items():
            source_path = icons_dir / source_name
            if source_path.exists():
                shutil.copy2(source_path, iconset_dir / iconset_name)

        # Convert to ICNS using iconutil
        icns_path = resources_path / "clock_app_icon.icns"
        result = subprocess.run(
            ['iconutil', '-c', 'icns', str(iconset_dir), '-o', str(icns_path)],
            capture_output=True,
            text=True)

        if result.returncode == 0:
            print("✅ Created ICNS icon file")
            # Clean up iconset directory
            shutil.rmtree(iconset_dir)
        else:
            print("⚠️  Could not create ICNS file, using PNG icon")
            # Fallback: copy the largest PNG icon
            largest_icon = icons_dir / "clock_app_icon_512x512.png"
            if largest_icon.exists():
                shutil.copy2(largest_icon, resources_path / "clock_app_icon.icns")

    except Exception as e:
        print(f"⚠️  Could not create ICNS icon: {e}")
        # Copy any available icon as fallback
        if (icons_dir / "clock_app_icon.png").exists():
            shutil.copy2(icons_dir / "clock_app_icon.png", resources_path / "clock_app_icon.icns")


def create_dmg_installer():
    """Create a DMG installer (optional)"""
    app_name = "Clock Timer Stopwatch"
    bundle_name = f"{app_name}.app"
    dmg_name = f"{app_name}.dmg"

    if not os.path.exists(bundle_name):
        print("❌ App bundle not found. Create the app bundle first.")
        return

    try:
        import subprocess

        # Remove existing DMG
        if os.path.exists(dmg_name):
            os.remove(dmg_name)

        # Create DMG
        subprocess.run([
            'hdiutil', 'create', '-volname', app_name, '-srcfolder', bundle_name, 
            '-ov', '-format', 'UDZO', dmg_name
        ], check=True)

        print(f"✅ Created installer: {dmg_name}")

    except subprocess.CalledProcessError:
        print("⚠️  Could not create DMG installer")
    except Exception as e:
        print(f"⚠️  DMG creation failed: {e}")


def setup_development_install():
    """Install the package in development mode"""
    print("📦 Installing package in development mode...")
    try:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-e", "."])
        print("✅ Package installed in development mode")
        print("   You can now run: python -m clock_stopwatch_timer")
        return True
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Could not install package: {e}")
        return False
    except Exception as e:
        print(f"⚠️  Installation failed: {e}")
        return False


def setup_dependencies():
    """Install dependencies before creating bundle"""
    print("📦 Installing dependencies...")
    try:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Could not install dependencies: {e}")
        return False
    except Exception as e:
        print(f"⚠️  Dependency installation failed: {e}")
        return False


if __name__ == "__main__":
    print("🕐 Creating macOS Application Bundle for Clock Timer Stopwatch...")
    
    # Check if we're in the right directory
    if not os.path.exists("src/clock_stopwatch_timer"):
        print("❌ Package not found at src/clock_stopwatch_timer. Please run this script from the project root directory.")
        sys.exit(1)
    
    # Offer to install dependencies and package
    print("\n📦 Would you like to install dependencies and setup the package? (recommended) (y/n): ", end="")
    try:
        response = input().lower().strip()
        if response in ['y', 'yes']:
            if not setup_dependencies():
                print("⚠️  Continuing without dependency installation...")
            if not setup_development_install():
                print("⚠️  Continuing without development installation...")
    except (EOFError, KeyboardInterrupt):
        pass
    
    bundle_name = create_app_bundle()

    print("\n📦 Would you like to create a DMG installer? (y/n): ", end="")
    try:
        response = input().lower().strip()
        if response in ['y', 'yes']:
            create_dmg_installer()
    except (EOFError, KeyboardInterrupt):
        pass

    print("\n🎉 Application bundle creation complete!")
    print(f"🚀 Launch: Double-click {bundle_name}")
    print(f"📱 Install: Drag {bundle_name} to Applications folder")
    print(f"🕐 Features: Clock with alarms, precision timer, and stopwatch with lap times!")
    print(f"🔊 Custom alarm sounds supported (WAV, MP3, OGG)")
    print(f"\n💻 Development commands:")
    print(f"   python -m clock_stopwatch_timer      # Run from source")
    print(f"   pip install -e .                     # Install in dev mode")
    print(f"   clock-timer-stopwatch                # Run via entry point")