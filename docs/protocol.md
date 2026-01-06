# MSI Mystic Light HID Protocol for X870E ARGB

## Device Identification

The MSI Mystic Light controller on X870E boards appears as a USB HID device:

| Property | Value |
|----------|-------|
| Vendor ID | 0x0DB0 |
| Product ID | 0x0076 |
| Device path | /dev/hidraw* (varies) |

To find your device:
```bash
for f in /dev/hidraw*; do
    udevadm info -a "$f" 2>/dev/null | grep -q "0db0" && echo "$f: MSI Mystic Light"
done
```

## Report Structure

ARGB control uses HID feature reports with a 761-byte buffer.

### Report ID 0x51 (ARGB Control)

```
Offset  Size  Value       Description
------  ----  ----------  -----------
0       1     0x51        Report ID
1       1     0x09        Fixed header (command type)
2       1     0x04        Zone type: ARGB
3       1     0-2         ARGB header number
4       1     0x00        Reserved
5       1     0x00        Reserved
6       1     60          LED count
7-186   180   RGB data    60 LEDs x 3 bytes (R, G, B)
187-760 574   0x00        Padding
```

### ARGB Header Mapping

| Header Number | Physical Header |
|---------------|-----------------|
| 0 | JARGB1 |
| 1 | JARGB2 |
| 2 | JARGB3 |

Each header must be addressed separately with its own feature report.

## Zone Types (byte 2)

Based on OpenRGB MSIMysticLight185Controller, these zone types exist:

| Value | Zone Type |
|-------|-----------|
| 0x04 | ARGB (JARGB headers) |
| 0x06 | JAF (addressable fan header) |
| 0x08 | EZ LED |

Only ARGB (0x04) has been tested and confirmed working on X870E.

## Python Implementation

```python
import fcntl

# HID ioctl for feature report
HIDIOCSFEATURE = lambda length: 0xC0004806 | (length << 16)

def set_argb(device_path, header_num, r, g, b):
    with open(device_path, "rb+", buffering=0) as f:
        buf = bytearray(761)
        buf[0] = 0x51        # Report ID
        buf[1] = 0x09        # Fixed header
        buf[2] = 0x04        # ARGB type
        buf[3] = header_num  # 0, 1, or 2
        buf[6] = 60          # LED count

        for i in range(60):
            buf[7 + i*3] = r
            buf[7 + i*3 + 1] = g
            buf[7 + i*3 + 2] = b

        fcntl.ioctl(f.fileno(), HIDIOCSFEATURE(761), buf)
```

## Discovery Process

This protocol was discovered by:

1. Examining OpenRGB's MSIMysticLight185Controller source code
2. Testing various report IDs (0xB0, 0xB1, 0x90-0x93, 0x50, 0x51, 0x52)
3. Finding that 0x51 with the correct header structure controls ARGB
4. Mapping physical JARGB headers to header numbers through trial and error

## Other Report IDs (Untested)

OpenRGB suggests these may exist but weren't needed for ARGB control:

- 0x52: Main board LED zones
- 0xB0: Color setting
- 0xB1: Mode setting

## References

- OpenRGB MSIMysticLight185Controller: `Controllers/MSIMysticLightController/MSIMysticLight185Controller/`
- Linux HID documentation: `linux/hidraw.h`
