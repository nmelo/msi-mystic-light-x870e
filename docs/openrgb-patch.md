# Adding MSI PRO X870E-P WIFI to OpenRGB

OpenRGB 0.9 doesn't include the MSI PRO X870E-P WIFI in its board whitelist. Here's how to add it.

## Board Information

| Property | Value |
|----------|-------|
| Board Name | MSI PRO X870E-P WIFI |
| Board ID | MS-7E70 |
| Chipset | AMD X870E |

## Patch Location

File: `Controllers/MSIMysticLightController/MSIMysticLight185Controller/MSIMysticLight185Controller.h`

## Steps

1. Clone OpenRGB:
   ```bash
   git clone https://gitlab.com/CalcProgrammer1/OpenRGB.git
   cd OpenRGB
   ```

2. Find the board names array in `MSIMysticLight185Controller.h`:
   ```cpp
   static const char* msi_7e7x_185_board_names[] =
   {
       "MSI MEG X870E ACE (MS-7E06)",
       // ... other boards
   };
   ```

3. Add the X870E-P WIFI entry:
   ```cpp
   "MSI PRO X870E-P WIFI (MS-7E70)",
   ```

4. Update the corresponding config array index if needed. The board_names and board_configs arrays must match.

5. Build OpenRGB:
   ```bash
   qmake OpenRGB.pro
   make -j$(nproc)
   ```

6. Install:
   ```bash
   sudo make install
   # Or run directly: ./openrgb
   ```

## Verification

After rebuilding, run:
```bash
openrgb --list-devices
```

You should see "MSI MYSTIC LIGHT" with zones including:
- JAF
- JARGB 1
- JARGB 2
- JARGB 3

## Note on ARGB Control

Even with OpenRGB detecting the board, ARGB header control may not work through the OpenRGB interface. The `set_fan_rgb.py` script in this repo provides direct HID control that works reliably.

## Contributing Upstream

Consider submitting a merge request to OpenRGB to add this board officially:
https://gitlab.com/CalcProgrammer1/OpenRGB/-/merge_requests
