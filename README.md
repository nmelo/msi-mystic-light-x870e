# MSI Mystic Light ARGB Control for X870E on Linux

Control MSI motherboard ARGB headers from Linux without MSI Center. Tested on **MSI PRO X870E-P WIFI**.

## The Problem

MSI Mystic Light on Windows controls ARGB headers via a HID device. OpenRGB has partial support for MSI Mystic Light but lacks ARGB header control for X870E boards. This repo provides a working solution discovered through reverse engineering.

## Hardware Tested

- **Motherboard**: MSI PRO X870E-P WIFI (MS-7E70)
- **ARGB Fans**: 3x Corsair RS140 ARGB (each on separate JARGB header)
- **DRAM**: Corsair DDR5-6000 CL30 (detected as "Corsair Dominator Platinum" by OpenRGB)

## How It Works

The MSI Mystic Light controller appears as a USB HID device:
- **VID**: 0x0DB0
- **PID**: 0x0076

ARGB headers are controlled via HID feature reports with report ID `0x51`.

### HID Protocol

```
Report ID: 0x51
Buffer size: 761 bytes

Byte layout:
[0]     0x51        Report ID
[1]     0x09        Fixed header
[2]     0x04        ARGB type identifier
[3]     0-2         ARGB header number (0=JARGB1, 1=JARGB2, 2=JARGB3)
[4]     0x00        Reserved
[5]     0x00        Reserved
[6]     60          Number of LEDs
[7+]    RGB data    60 LEDs x 3 bytes (R, G, B format)
```

Each JARGB header must be addressed separately. Send to headers 0, 1, and 2 to control all three.

## Quick Start

### Prerequisites

```bash
# Find your HID device
ls /dev/hidraw*

# Check which one is MSI Mystic Light (look for 0db0:0076)
for f in /dev/hidraw*; do
    udevadm info -a "$f" 2>/dev/null | grep -q "0db0" && echo "$f"
done
```

### Control ARGB Fans

```bash
# Copy script
sudo cp scripts/set_fan_rgb.py /usr/local/bin/
sudo chmod +x /usr/local/bin/set_fan_rgb.py

# Turn on (dim white)
sudo python3 /usr/local/bin/set_fan_rgb.py 64 64 64

# Turn off
sudo python3 /usr/local/bin/set_fan_rgb.py 0 0 0

# Custom color (red)
sudo python3 /usr/local/bin/set_fan_rgb.py 255 0 0
```

### DRAM RGB (via OpenRGB)

OpenRGB handles DRAM RGB out of the box for Corsair modules:

```bash
# Install OpenRGB
sudo apt install openrgb

# Turn on DRAM (both sticks)
openrgb --noautoconnect -d 0 -c 404040 -d 1 -c 404040

# Turn off DRAM
openrgb --noautoconnect -d 0 -c 000000 -d 1 -c 000000
```

### Scheduled RGB (8am on, 8pm off)

Install the systemd services:

```bash
sudo cp systemd/*.service systemd/*.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now rgb-on.timer rgb-off.timer
```

## Files

```
scripts/
  set_fan_rgb.py      # Main ARGB control script
systemd/
  rgb-on.service      # Turn on DRAM + fans
  rgb-off.service     # Turn off DRAM + fans
  rgb-on.timer        # 8am trigger
  rgb-off.timer       # 8pm trigger
docs/
  protocol.md         # Detailed HID protocol documentation
  openrgb-patch.md    # Notes on adding X870E to OpenRGB
```

## OpenRGB X870E Support

OpenRGB 0.9 doesn't include MSI PRO X870E-P WIFI in its board whitelist. To add it:

1. Edit `Controllers/MSIMysticLightController/MSIMysticLight185Controller/MSIMysticLight185Controller.h`
2. Add to `msi_7e7x_185_board_names[]`:
   ```cpp
   "MSI PRO X870E-P WIFI (MS-7E70)",
   ```
3. Rebuild OpenRGB

See `docs/openrgb-patch.md` for full instructions.

## Troubleshooting

### Permission denied on /dev/hidraw*

```bash
# Add udev rule
echo 'SUBSYSTEM=="hidraw", ATTRS{idVendor}=="0db0", ATTRS{idProduct}=="0076", MODE="0666"' | \
    sudo tee /etc/udev/rules.d/99-msi-mystic-light.rules
sudo udevadm control --reload-rules
sudo udevadm trigger
```

### Wrong hidraw device

The script defaults to `/dev/hidraw1`. If your device is different, edit the script or pass it as an environment variable.

### Only some fans respond

Each JARGB header (0, 1, 2) controls one fan. Verify which physical header each fan is connected to by testing one at a time:

```bash
# Test JARGB1 only
sudo python3 -c "
import fcntl
HIDIOCSFEATURE = lambda l: 0xC0004806 | (l << 16)
buf = bytearray(761)
buf[0], buf[1], buf[2], buf[3], buf[6] = 0x51, 0x09, 0x04, 0, 60
for i in range(60): buf[7+i*3], buf[8+i*3], buf[9+i*3] = 0, 0, 255
with open('/dev/hidraw1', 'rb+', buffering=0) as f:
    fcntl.ioctl(f.fileno(), HIDIOCSFEATURE(761), buf)
"
```

Change `buf[3]` to 0, 1, or 2 to test each header.

## Contributing

Found another MSI board that works? Protocol details for other zones (JAF, EZ LED, etc.)? PRs welcome!

## Related Projects

- [OpenRGB](https://gitlab.com/CalcProgrammer1/OpenRGB) - Open source RGB control
- [MSI-RGB](https://github.com/nagisa/msi-rgb) - Another MSI RGB project (older boards)

## License

MIT
