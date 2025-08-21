#!/usr/bin/env python3
"""
Create macOS Application Icon for Clock, Timer & Stopwatch
Generates a high-resolution clock icon with timer and stopwatch elements
"""

from PIL import Image, ImageDraw, ImageFont
import os
import math


def create_icon():
    """Create a modern clock icon with timer and stopwatch elements"""

    # Create high-resolution image for icon (1024x1024 for macOS)
    size = 1024
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Background with rounded corners (elegant dark blue)
    margin = 80
    bg_rect = [margin, margin, size - margin, size - margin]

    # Draw rounded rectangle background (midnight blue)
    corner_radius = 120
    draw.rounded_rectangle(bg_rect, corner_radius,
                           fill=(25, 25, 55, 255))  # Dark blue

    # Add subtle border with metallic accent
    border_margin = margin - 10
    border_rect = [
        border_margin, border_margin, size - border_margin,
        size - border_margin
    ]
    draw.rounded_rectangle(border_rect,
                           corner_radius + 10,
                           outline=(192, 192, 192, 180),  # Silver accent
                           width=8)

    center_x = size // 2
    center_y = size // 2
    
    # Draw main clock face
    clock_radius = 300
    
    # Outer ring (chrome/silver)
    draw.ellipse([center_x - clock_radius - 20, center_y - clock_radius - 20,
                 center_x + clock_radius + 20, center_y + clock_radius + 20],
                fill=(169, 169, 169, 255), outline=(128, 128, 128, 255), width=4)
    
    # Inner clock face (white)
    draw.ellipse([center_x - clock_radius, center_y - clock_radius,
                 center_x + clock_radius, center_y + clock_radius],
                fill=(248, 248, 255, 255), outline=(200, 200, 200, 255), width=3)
    
    # Draw hour markers
    for hour in range(12):
        angle = hour * 30 - 90  # Start from 12 o'clock
        
        # Major hour markers (12, 3, 6, 9)
        if hour % 3 == 0:
            marker_length = 40
            marker_width = 6
            marker_color = (50, 50, 50, 255)
        else:
            marker_length = 25
            marker_width = 3
            marker_color = (100, 100, 100, 255)
        
        # Calculate marker positions
        outer_x = center_x + (clock_radius - 20) * math.cos(math.radians(angle))
        outer_y = center_y + (clock_radius - 20) * math.sin(math.radians(angle))
        inner_x = center_x + (clock_radius - 20 - marker_length) * math.cos(math.radians(angle))
        inner_y = center_y + (clock_radius - 20 - marker_length) * math.sin(math.radians(angle))
        
        draw.line([(outer_x, outer_y), (inner_x, inner_y)], 
                 fill=marker_color, width=marker_width)
    
    # Draw numbers for major hours
    try:
        number_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 45)
    except:
        number_font = ImageFont.load_default()
    
    for hour in [12, 3, 6, 9]:
        angle = (hour % 12) * 30 - 90
        number_x = center_x + (clock_radius - 70) * math.cos(math.radians(angle))
        number_y = center_y + (clock_radius - 70) * math.sin(math.radians(angle))
        
        text = str(hour) if hour != 0 else "12"
        text_bbox = draw.textbbox((0, 0), text, font=number_font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        
        text_x = number_x - text_width // 2
        text_y = number_y - text_height // 2
        
        draw.text((text_x, text_y), text, font=number_font, 
                 fill=(30, 30, 30, 255))
    
    # Draw clock hands showing 10:10 (traditional clock display time)
    # Hour hand (pointing to 10)
    hour_angle = (10 * 30) - 90  # 10 o'clock
    hour_length = clock_radius * 0.5
    hour_end_x = center_x + hour_length * math.cos(math.radians(hour_angle))
    hour_end_y = center_y + hour_length * math.sin(math.radians(hour_angle))
    draw.line([(center_x, center_y), (hour_end_x, hour_end_y)], 
             fill=(50, 50, 50, 255), width=12)
    
    # Minute hand (pointing to 2, which is 10 minutes)
    minute_angle = (2 * 30) - 90  # 2 o'clock position (10 minutes)
    minute_length = clock_radius * 0.75
    minute_end_x = center_x + minute_length * math.cos(math.radians(minute_angle))
    minute_end_y = center_y + minute_length * math.sin(math.radians(minute_angle))
    draw.line([(center_x, center_y), (minute_end_x, minute_end_y)], 
             fill=(70, 70, 70, 255), width=8)
    
    # Second hand (red, pointing to 12)
    second_angle = -90  # 12 o'clock
    second_length = clock_radius * 0.9
    second_end_x = center_x + second_length * math.cos(math.radians(second_angle))
    second_end_y = center_y + second_length * math.sin(math.radians(second_angle))
    draw.line([(center_x, center_y), (second_end_x, second_end_y)], 
             fill=(220, 20, 20, 255), width=4)
    
    # Center dot
    center_radius = 15
    draw.ellipse([center_x - center_radius, center_y - center_radius,
                 center_x + center_radius, center_y + center_radius],
                fill=(50, 50, 50, 255))
    
    # Add timer element (arc in upper right)
    timer_center_x = center_x + clock_radius // 2
    timer_center_y = center_y - clock_radius // 2
    timer_radius = 60
    
    # Timer background circle
    draw.ellipse([timer_center_x - timer_radius, timer_center_y - timer_radius,
                 timer_center_x + timer_radius, timer_center_y + timer_radius],
                fill=(255, 255, 255, 200), outline=(100, 100, 100, 255), width=3)
    
    # Timer arc (showing countdown progress)
    arc_bbox = [timer_center_x - timer_radius + 5, timer_center_y - timer_radius + 5,
               timer_center_x + timer_radius - 5, timer_center_y + timer_radius - 5]
    draw.arc(arc_bbox, start=-90, end=180, fill=(255, 140, 0, 255), width=8)
    
    # Timer label
    try:
        timer_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
    except:
        timer_font = ImageFont.load_default()
    
    timer_text = "5:30"
    timer_bbox = draw.textbbox((0, 0), timer_text, font=timer_font)
    timer_text_width = timer_bbox[2] - timer_bbox[0]
    timer_text_height = timer_bbox[3] - timer_bbox[1]
    timer_text_x = timer_center_x - timer_text_width // 2
    timer_text_y = timer_center_y - timer_text_height // 2
    
    draw.text((timer_text_x, timer_text_y), timer_text, font=timer_font, 
             fill=(30, 30, 30, 255))
    
    # Add stopwatch element (in lower left)
    stopwatch_center_x = center_x - clock_radius // 2
    stopwatch_center_y = center_y + clock_radius // 2
    stopwatch_radius = 55
    
    # Stopwatch background
    draw.ellipse([stopwatch_center_x - stopwatch_radius, stopwatch_center_y - stopwatch_radius,
                 stopwatch_center_x + stopwatch_radius, stopwatch_center_y + stopwatch_radius],
                fill=(255, 255, 255, 200), outline=(100, 100, 100, 255), width=3)
    
    # Stopwatch hand
    sw_hand_angle = 45  # 45 degrees
    sw_hand_length = stopwatch_radius * 0.7
    sw_hand_end_x = stopwatch_center_x + sw_hand_length * math.cos(math.radians(sw_hand_angle))
    sw_hand_end_y = stopwatch_center_y + sw_hand_length * math.sin(math.radians(sw_hand_angle))
    draw.line([(stopwatch_center_x, stopwatch_center_y), (sw_hand_end_x, sw_hand_end_y)], 
             fill=(0, 150, 0, 255), width=4)
    
    # Stopwatch center dot
    sw_center_radius = 6
    draw.ellipse([stopwatch_center_x - sw_center_radius, stopwatch_center_y - sw_center_radius,
                 stopwatch_center_x + sw_center_radius, stopwatch_center_y + sw_center_radius],
                fill=(50, 50, 50, 255))
    
    # Stopwatch label
    try:
        sw_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
    except Exception as e:
        sw_font = ImageFont.load_default()
    
    sw_text = "00:15.42"
    sw_bbox = draw.textbbox((0, 0), sw_text, font=sw_font)
    sw_text_width = sw_bbox[2] - sw_bbox[0]
    sw_text_x = stopwatch_center_x - sw_text_width // 2
    sw_text_y = stopwatch_center_y + stopwatch_radius + 10
    
    draw.text((sw_text_x, sw_text_y), sw_text, font=sw_font, 
             fill=(30, 30, 30, 255))

    # Add title text at the bottom
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 48)
    except:
        title_font = ImageFont.load_default()

    title = "TimeKeeper"
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    title_x = (size - title_width) // 2
    title_y = size - 150

    # Draw title with shadow
    draw.text((title_x + 2, title_y + 2),
              title,
              font=title_font,
              fill=(0, 0, 0, 120))
    draw.text((title_x, title_y), title, font=title_font, 
             fill=(255, 255, 255, 255))

    return img


def create_icon_set():
    """Create a complete icon set for macOS"""

    base_icon = create_icon()

    # Icon sizes for macOS
    sizes = [16, 32, 64, 128, 256, 512, 1024]

    # Create icons directory
    if not os.path.exists("icons"):
        os.makedirs("icons")

    for size in sizes:
        # Resize image with high quality
        resized = base_icon.resize((size, size), Image.Resampling.LANCZOS)

        # Save as PNG
        filename = f"icons/clock_app_icon_{size}x{size}.png"
        resized.save(filename, "PNG")
        print(f"Created {filename}")

    # Save the main icon
    base_icon.save("icons/clock_app_icon.png", "PNG")
    print("Created icons/clock_app_icon.png")

    # Create ICO file for cross-platform compatibility
    ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128),
                 (256, 256)]
    ico_images = []

    for size in ico_sizes:
        resized = base_icon.resize(size, Image.Resampling.LANCZOS)
        ico_images.append(resized)

    # Save as ICO
    ico_images[0].save("icons/clock_app_icon.ico", format="ICO", sizes=ico_sizes)
    print("Created icons/clock_app_icon.ico")

    print("\nIcon set created successfully!")
    print("For macOS app bundle, use the PNG files.")
    print("For cross-platform compatibility, use the ICO file.")
    print("Icon features:")
    print("  • Classic analog clock face showing 10:10")
    print("  • Timer element (upper right) showing countdown")
    print("  • Stopwatch element (lower left) showing elapsed time")
    print("  • Professional chrome and silver styling")
    print("  • High-resolution design suitable for all sizes")


if __name__ == "__main__":
    create_icon_set()