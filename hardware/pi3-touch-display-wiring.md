# Pi 3 + Touch Display 2 wiring and assembly

Audience: Michael, doing the physical build on his own Raspberry Pi 3.
Display: official **Raspberry Pi Touch Display 2, 7-inch** (natively portrait, physically mounted landscape in the bot head), already in the inventory.

Do every cable connection with the Pi unplugged from power.

## Parts needed for this step

From the Touch Display 2 box:

- 7-inch Touch Display 2
- **15-way to 15-way** DSI flat flexible cable (FFC) for Pi 3. For this 7-inch display, Pi 5 instead uses the supplied **22-way to 15-way Standard–Mini Display FFC**; the **22-way to 22-way Mini–Mini** cable is only for the 10-inch Touch Display 2 and is not correct here.
- supplied GPIO power cable
- supplied M2.5 screws

Also needed:

- Raspberry Pi 3 Model B or Model B+
- 5 V micro-USB power supply, 2.5 A class or better
- imaged microSD card
- small Phillips/cross-head screwdriver

See [`bom.md`](./bom.md) for inventory gaps and what not to order yet.

## 1. Connect the DSI ribbon to the display

The DSI ribbon carries both video and touch data.

1. Use the **15-way to 15-way** FFC from the display box.
2. Slide the retaining clip outward on both sides of the display's FFC connector.
3. Insert the ribbon fully, with the metal contacts facing **up, away from the Touch Display 2**.
4. Slide the retaining clip back into place. Both sides should be evenly closed.
5. Do not fold the ribbon or put a sharp crease in it.

## 2. Connect the DSI ribbon to the Pi 3

1. Find the Pi connector labelled `DISPLAY`/`DSI`, between the HDMI port and the board edge; do not use the camera connector.
2. Slide the retaining clip upward/outward.
3. Insert the other end of the ribbon fully. The metal contacts face **toward the Ethernet and USB-A ports**.
4. Close the retaining clip evenly.
5. Check that the ribbon is not twisted, pinched, or strained.

Raspberry Pi Model B+ and later boards auto-detect Touch Display 2. A standard Pi 3 does **not** need a Compute Module-style `dtoverlay` entry for the display to work.

## 3. Connect display power from the GPIO header

The display has no separate power input. It is powered by the Pi through the supplied GPIO power cable.

1. Plug the smaller end of the supplied GPIO power cable into `J1` on the Touch Display 2.
2. Hold the Pi with its USB and Ethernet ports facing **down**.
3. Plug the three-hole GPIO housing vertically into the **top-right** of the GPIO header so it spans the outer row's first three positions.
4. The orientation is critical on both Pi 3 and Pi 5: the red 5 V conductor belongs at **pin 2**, the blank middle hole sits over **pin 4**, and the black ground conductor belongs at **pin 6**.

![Pi 5 GPIO power plug pin placement](pi5-display-power-pins.png)

Do not improvise a different GPIO pinout. Raspberry Pi warns that incorrect connection can damage the display.

## 4. Mount the Pi on the display

1. Align the Pi's four mounting holes with the four standoffs on the back of the Touch Display 2.
2. For the final horizontal head, choose the mounting rotation that leaves the Pi in this orientation when the display is landscape and viewed from the rear: GPIO along the upper edge, USB/Ethernet at the right, DSI at the left, and micro-USB/HDMI along the bottom.
3. Use four supplied M2.5 screws. Do not substitute longer screws; Raspberry Pi does not publish the standoff thread depth, and screws that are too long can damage the display.
4. Tighten until secure, stopping as soon as the board is held firmly. Do not cross-thread or overtighten.
5. The Pi should be supported only by its mounting holes/standoffs, never by connector shells or solder joints.

## 5. Power input and strain relief

Power enters only through the Pi's micro-USB input:

```text
 mains supply → quality 5 V / 2.5 A micro-USB supply → Pi 3 micro-USB
 Pi GPIO pin 2 (red, 5 V) and pin 6 (black, GND), with the blank hole over pin 4 → supplied GPIO power cable → display J1
 Pi DISPLAY/DSI connector → correct board-specific FFC (15-to-15 for Pi 3, 22-to-15 for Pi 5) → display DSI connector (video + touch)
```

Use a 2.5 A-class or better supply. The display is listed at roughly 2.4 W total and its backlight at about 5 V / 450 mA, while Chromium kiosk operation raises Pi consumption. Low-current phone chargers or long/thin cables can cause under-voltage warnings.

Inside the final housing:

- leave a gentle service loop in the DSI ribbon, with no sharp folds
- leave slack in the GPIO power cable
- route both clear of screw posts, shell seams, and vents
- clamp or strain-relieve the external power cable so a pull does not reach the Pi micro-USB connector
- keep conductive PCB areas inaccessible through exterior openings

## 6. First power-on

1. Insert the imaged microSD card.
2. Connect the micro-USB power supply to the Pi.
3. Wait up to a minute. The display can remain dark during early boot before Raspberry Pi OS starts outputting to it.
4. The panel's expected native mode is **720 × 1280**. The kiosk software rotates the desktop output to **1280 × 720 landscape** for the horizontal bot head.

If nothing appears:

- confirm the Pi actually boots (green activity LED)
- reseat both ends of the DSI ribbon and check contact direction
- reseat the GPIO power cable and verify pin orientation
- update Raspberry Pi OS after network setup
- only then suspect software configuration

## 7. Landscape touch behavior

Touch Display 2 is natively portrait; the 7-inch panel's first/native mode is 720 × 1280. The bot head mounts it horizontally, so the desktop output must be rotated to a 1280 × 720 landscape viewport. The DSI connection carries touch data as well as video, and Raspberry Pi OS desktop rotation applies the corresponding touch mapping automatically.

The kiosk installer applies transform `90` before Chromium starts. If the final housing orientation makes the image upside down, write `270` to `~/.config/devin-bot-kiosk/display-transform` and reboot, or use the desktop display controls:

1. Open **Preferences → Control Centre → Screens**.
2. Right-click the Touch Display 2 output, usually `DSI-1`.
3. Choose the orientation that matches the physical mount.
4. Apply and keep the change.

Avoid Compute Module overlay examples unless Raspberry Pi's Touch Display 2 documentation says they are required for a future non-desktop build; they are not the baseline for this standard Pi 3 kiosk.

## 8. Thermal and housing constraints

No fan is planned in this iteration.

- Preserve lower/rear intake and upper/rear exhaust paths.
- Plan roughly 500–800 mm² open area per intake/exhaust bank unless thermal testing shows the bot can run cooler.
- Keep vents indirect/labyrinths where practical so fingers cannot touch PCB conductors.
- Do not block the Pi SoC area directly against plastic or foam.
- Run the 30-minute Chromium soak before closing the final housing. If the Pi approaches thermal throttling, add a small passive heatsink and/or enlarge vents before changing the electrical design.

## 9. Safe shutdown

Do not routinely remove power while Raspberry Pi OS is running; that can corrupt the microSD card.

Preferred shutdown from SSH:

```bash
ssh <username>@devin-bot-eyes.local 'sudo shutdown -h now'
```

Wait until activity stops before disconnecting power.

## Sources

- [Raspberry Pi Touch Display 2 documentation](https://www.raspberrypi.com/documentation/accessories/touch-display-2.html)
- [Raspberry Pi Touch Display 2 product page](https://www.raspberrypi.com/products/touch-display-2/)
- [Touch Display 2 7-inch product brief PDF](https://pip-assets.raspberrypi.com/categories/1083-raspberry-pi-touch-display-2/documents/RP-010429-MM-3-touch-display-2-7-inch-product-brief.pdf)
- [Official Touch Display 2 7-inch STEP archive](https://pip-assets.raspberrypi.com/categories/1083-raspberry-pi-touch-display-2/documents/RP-009154-DD-3-raspberry-pi-touch-display-2-step-7inch.zip)
- [Raspberry Pi kiosk-mode tutorial](https://www.raspberrypi.com/tutorials/how-to-use-a-raspberry-pi-in-kiosk-mode/)
- [Raspberry Pi 3 Model B product page](https://www.raspberrypi.com/products/raspberry-pi-3-model-b/)
