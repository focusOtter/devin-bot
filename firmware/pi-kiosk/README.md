# Pi 3 kiosk setup for the Devin bot eyes

This directory contains the kiosk installer, launcher, display-rotation helper, validation helper, and a local display/touch test pattern for Michael's Raspberry Pi 3 + official Raspberry Pi Touch Display 2 (7-inch panel mounted landscape in the bot head).

The intended end state is:

- physical display horizontal in landscape
- panel native **720 × 1280** output rotated by the desktop to a **1280 × 720** landscape viewport
- touch working in landscape
- power-on → Raspberry Pi OS desktop autologin → fullscreen Chromium kiosk
- kiosk loads the eyes web app URL once Product Engineering provides it
- no sound, microphone, camera, keyboard, or mouse required in normal use

The software path uses the current Raspberry Pi OS desktop/labwc kiosk flow recommended by Raspberry Pi, rather than a custom Lite/cage build. It is heavier than Lite, but it is the lower-risk option on hardware Michael has to configure and troubleshoot himself.

## Files

| File | Purpose |
|---|---|
| `install-devin-bot-kiosk.sh` | Installs/copies kiosk files, configures desktop autologin and screen blanking, saves the app URL. |
| `start-devin-bot-kiosk.sh` | Runtime launcher copied to `~/devin-bot-kiosk`; starts Chromium fullscreen and restarts it if the process exits. |
| `validate-devin-bot-kiosk.sh` | Best-effort checks for DSI mode, touch input, autostart, autologin, Chromium, and configured URL. |
| `configure-devin-bot-display.sh` | Applies the landscape rotation inside the labwc session before Chromium starts. |
| `test-pattern.html` | Local 1280×720-style black/cyan display and touch test used until the eyes URL is live. |

## 1. Wire the hardware first

Follow [`../../hardware/pi3-touch-display-wiring.md`](../../hardware/pi3-touch-display-wiring.md). In short: use the correct DSI ribbon for this 7-inch display and board (15-way-to-15-way for Pi 3, the supplied 22-way-to-15-way Standard–Mini Display FFC for Pi 5; the 22-way-to-22-way Mini–Mini cable is only for the 10-inch display), power the display through the supplied GPIO cable with red on pin 2 (5 V), the blank middle hole over pin 4, black on pin 6 (GND), and power the Pi with a good 5 V / 2.5 A supply. See the pin placement picture at [`../../hardware/pi5-display-power-pins.png`](../../hardware/pi5-display-power-pins.png).

## 2. Image Raspberry Pi OS

On Michael's computer:

1. Open Raspberry Pi Imager.
2. Choose the Pi 3.
3. Choose current **Raspberry Pi OS (64-bit) with desktop**. Do not choose Lite for this setup path.
4. Choose the microSD card.
5. In OS customization, set:
   - hostname: `devin-bot-eyes`
   - a real username and password
   - Wi-Fi SSID/password, unless Ethernet will be used
   - correct locale/timezone/keyboard
   - SSH enabled
6. Write the card and insert it in the Pi.

Use a strong SSH credential or key-based SSH. This kiosk will run unattended.

## 3. First boot and update

1. Power the Pi and wait up to a minute for desktop output.
2. The Touch Display 2 may initially show the Raspberry Pi OS desktop in its native portrait orientation; the kiosk install rotates it to landscape before launching Chromium.
3. From another computer, connect:

   ```bash
   ssh <username>@devin-bot-eyes.local
   ```

   Replace `<username>` with the Imager username. If `.local` does not resolve, use the Pi's IP address.

4. Update the OS:

   ```bash
   sudo apt update
   sudo apt full-upgrade -y
   sudo reboot
   ```

## 4. Copy the kiosk files to the Pi

Either clone this private repo on the Pi using Michael's GitHub authentication:

```bash
git clone https://github.com/focusOtter/devin-bot.git
cd devin-bot/firmware/pi-kiosk
```

or, from a computer that already has this repo checked out, copy just the kiosk directory:

```bash
scp -r firmware/pi-kiosk <username>@devin-bot-eyes.local:~/devin-bot-pi-kiosk
ssh <username>@devin-bot-eyes.local
cd ~/devin-bot-pi-kiosk
```

## 5. Install the kiosk in test mode

From the kiosk directory on the Pi:

```bash
chmod +x install-devin-bot-kiosk.sh
./install-devin-bot-kiosk.sh --test
sudo reboot
```

The installer:

- installs Chromium if needed
- configures desktop autologin
- disables screen blanking through `raspi-config`
- copies the launcher, landscape-rotation helper, and test pattern into `~/devin-bot-kiosk`
- writes `~/.config/labwc/autostart`

After reboot, the Pi should open a fullscreen black/cyan test pattern without any keyboard or mouse input.

## 6. Validate display and touch

Run:

```bash
~/devin-bot-kiosk/validate-devin-bot-kiosk.sh
```

Expected key result: a connected DSI display whose first/native panel mode is `720x1280`, plus a landscape desktop transform (90 by default, or 270 if the final housing orientation requires it).

Manual checks:

1. Touch the screen. The test page should brighten briefly and increment its touch counter.
2. Confirm the page is upright in landscape and reports a viewport near 1280×720.
3. Confirm there is no desktop taskbar or browser chrome visible.
4. Power-cycle the Pi. It should return to the test page without input.
5. Run it for 30 minutes and watch for under-voltage warnings or thermal throttling.

If the screen is upside down after final mechanical assembly, write `270` to `~/.config/devin-bot-kiosk/display-transform` and reboot (the default is `90`). Alternatively correct it once in **Preferences → Control Centre → Screens** by rotating the `DSI-1` output. Do not manually edit touch-axis inversion settings for the desktop build; desktop rotation handles the touch mapping.

## 7. Switch to the real eyes app URL

Once the Pi is ready for the production eyes app, run:

```bash
cd ~/devin-bot-pi-kiosk   # or the repo path used above
./install-devin-bot-kiosk.sh --url 'https://devin-bot-one.vercel.app/?housing=0'
sudo reboot
```

To return to the local test pattern:

```bash
./install-devin-bot-kiosk.sh --test --skip-apt
sudo reboot
```

The `?housing=0` query is required for the physical kiosk: it hides the web-drawn housing (the printed shell supplies that exterior) and restricts poke input to the eye pill. The URL is stored in:

```text
~/.config/devin-bot-kiosk/eyes-url
```

Delete that file or rerun with `--test` to use the local test pattern again.

### Touch behavior acceptance on the Pi

The Pi is not responsible for inventing expression behavior; it must faithfully deliver touches to the eyes web app. After switching to the production URL, verify these phases on the actual Touch Display 2:

| Phase | Hardware verification |
|---|---|
| Poke input | One finger touching down inside either eye pill changes the expression immediately, before finger release. |
| Hit area | Touches across the whole exposed eye pill register, including near its edges/corners. The printed shell's final eye opening is 154 × 71 mm with R30 corners, centered 7 mm below screen center and fully inside the active screen. Touches on the 74 × 12 mm status window or elsewhere outside the eye opening do nothing. |
| Single poke | A second simultaneous finger does not create extra pokes. A long press does not open a menu or create a different action. |
| Press feedback | The touched eye visibly squashes for about 185 ms on every accepted poke. |
| Escalation | Five pokes less than 5 s apart step through curious → happy → suspicious → amber annoyed → red shaking upset, one step per poke. |
| Escalation reset | After a gap longer than 5 s, the next poke returns to curious rather than continuing the prior count. |
| Cooldown | Red upset holds about 4.5 s after the last poke, drops to amber annoyed, then returns to neutral cyan after 8 s without pokes. |
| Blinking | Eyes blink in neutral and the non-upset reaction states, but not while red/upset. |

Enter/Space keyboard pokes are part of the web-app spec but are optional for this hardware iteration because the normal kiosk has no keyboard. If Michael attaches one for setup, a single press of either key should poke and held-key repeats should not repeatedly poke.

A failure inside the eye pill usually means display rotation/touch mapping is wrong or the URL is missing `?housing=0`; a wrong expression sequence is a web-app issue, not a Pi kiosk issue.

## 8. Boot flow and maintenance

Boot flow:

```text
power on
→ Raspberry Pi OS graphical target
→ LightDM desktop autologin
→ labwc session
→ ~/.config/labwc/autostart
→ ~/devin-bot-kiosk/start-devin-bot-kiosk.sh
→ Chromium --kiosk <eyes URL or local test pattern>
```

The launcher loops so Chromium restarts if its process exits. For maintenance over SSH, stop the loop before stopping Chromium:

```bash
pkill -f start-devin-bot-kiosk.sh
pkill chromium
```

Then edit the URL or rerun the installer. Restart the Pi when finished.

Useful logs/checks:

```bash
journalctl -b --no-pager | tail -100
cat /sys/class/drm/card*-DSI-*/modes 2>/dev/null
cat /proc/bus/input/devices
vcgencmd measure_temp
vcgencmd get_throttled
```

`vcgencmd get_throttled` should remain `throttled=0x0` during a healthy soak. Nonzero bits can indicate current or historical under-voltage/thermal events; decode them with Raspberry Pi's documentation before changing hardware.

## 9. Troubleshooting

| Symptom | First checks |
|---|---|
| Display never turns on | Pi boots? DSI ribbon orientation/seating? GPIO power cable on correct pins? Correct board-specific FFC (15-to-15 on Pi 3, 22-to-15 on Pi 5)? OS updated? |
| HDMI works but DSI does not | Reseat DSI at both ends; confirm contacts face the documented direction; inspect ribbon for sharp folds. |
| Display works but touch does not | Check `/proc/bus/input/devices`; reseat DSI because touch uses the same ribbon; test after a full OS update. |
| Boots to desktop instead of kiosk | Confirm `~/.config/labwc/autostart` contains the launcher line; confirm desktop autologin is configured; run validation script. |
| Browser shows an error page | Check Wi-Fi/Ethernet; verify the URL from another device; remember the launcher waits only briefly for network at boot. |
| Screen blanks | Re-run `sudo raspi-config nonint do_blanking 1`, then reboot. |
| Under-voltage lightning bolt/warning | Use a proper 5 V / 2.5 A supply and short, thick micro-USB cable; do not power the display separately. |
| Chromium is slow | Confirm the app uses CSS transforms rather than heavy filters/WebGL; close desktop apps; Pi 3 is the minimum supported kiosk platform. |

## 10. Physical acceptance before closing the housing

- no under-voltage warnings in a 30-minute full-brightness kiosk soak
- temperature stable and below throttling in the same soak
- power-cycle recovery succeeds at least twice
- touch reaches the app in the intended upright landscape orientation
- power cable is strain-relieved
- DSI and GPIO power cables have gentle service loops and are not pinched
- all conductive PCB areas are inaccessible through the housing openings
