#!/usr/bin/env python3
"""
MSI Mystic Light ARGB Control for X870E motherboards.

Controls JARGB headers via HID feature reports.
Tested on MSI PRO X870E-P WIFI (MS-7E70).

Usage:
    set_fan_rgb.py R G B       # Set custom color (0-255 each)
    set_fan_rgb.py on          # Dim white (64, 64, 64)
    set_fan_rgb.py off         # Turn off (0, 0, 0)

Requires root or appropriate udev rules for /dev/hidraw access.
"""

import fcntl
import os
import sys

# HID ioctl for setting feature report
# Formula: direction (0xC0) | size << 16 | type ('H'=0x48) << 8 | nr (0x06)
HIDIOCSFEATURE = lambda length: 0xC0004806 | (length << 16)

# Default HID device - MSI Mystic Light appears as hidraw
# Find yours with: for f in /dev/hidraw*; do udevadm info -a "$f" | grep -q "0db0" && echo "$f"; done
HIDRAW_DEVICE = os.environ.get("MSI_HIDRAW", "/dev/hidraw1")


def set_argb_color(r: int, g: int, b: int, device: str = HIDRAW_DEVICE) -> None:
    """
    Set all JARGB headers to the specified RGB color.

    Args:
        r: Red component (0-255)
        g: Green component (0-255)
        b: Blue component (0-255)
        device: Path to hidraw device
    """
    with open(device, "rb+", buffering=0) as f:
        # Send to all 3 JARGB headers (0, 1, 2)
        for header_num in [0, 1, 2]:
            buf = bytearray(761)

            # Header structure for ARGB control
            buf[0] = 0x51      # Report ID
            buf[1] = 0x09      # Fixed header byte
            buf[2] = 0x04      # ARGB type identifier
            buf[3] = header_num  # JARGB header number (0, 1, or 2)
            buf[4] = 0x00      # Reserved
            buf[5] = 0x00      # Reserved
            buf[6] = 60        # Number of LEDs to address

            # Fill LED color data (RGB format, 60 LEDs max)
            for i in range(60):
                buf[7 + i * 3] = r
                buf[7 + i * 3 + 1] = g
                buf[7 + i * 3 + 2] = b

            fcntl.ioctl(f.fileno(), HIDIOCSFEATURE(761), buf)


def main():
    if len(sys.argv) == 4:
        try:
            r = int(sys.argv[1])
            g = int(sys.argv[2])
            b = int(sys.argv[3])
            if not all(0 <= c <= 255 for c in (r, g, b)):
                raise ValueError("RGB values must be 0-255")
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    elif len(sys.argv) == 2:
        if sys.argv[1] == "off":
            r, g, b = 0, 0, 0
        elif sys.argv[1] == "on":
            r, g, b = 64, 64, 64  # Dim white
        else:
            print(f"Unknown command: {sys.argv[1]}", file=sys.stderr)
            print("Usage: set_fan_rgb.py R G B  or  set_fan_rgb.py off/on")
            sys.exit(1)
    else:
        print("MSI Mystic Light ARGB Control")
        print()
        print("Usage:")
        print("  set_fan_rgb.py R G B    Set custom color (0-255 each)")
        print("  set_fan_rgb.py on       Dim white")
        print("  set_fan_rgb.py off      Turn off")
        print()
        print(f"Using device: {HIDRAW_DEVICE}")
        print("Set MSI_HIDRAW environment variable to override.")
        sys.exit(1)

    try:
        set_argb_color(r, g, b)
        print(f"Set ARGB to RGB({r}, {g}, {b})")
    except FileNotFoundError:
        print(f"Error: Device {HIDRAW_DEVICE} not found", file=sys.stderr)
        print("Check that MSI Mystic Light HID device exists.", file=sys.stderr)
        sys.exit(1)
    except PermissionError:
        print(f"Error: Permission denied for {HIDRAW_DEVICE}", file=sys.stderr)
        print("Run with sudo or set up udev rules.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
