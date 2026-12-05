# focusotter5 camera report

Camera: Arkmicro `USB2.0 PC CAMERA`, USB IDs `18ec:9186`, UVC device at `/dev/video0` on Pi 5 `focusotter5`.

Chromium on the Pi: `Chromium 156.0.8078.114 built on Debian GNU/Linux 13 (trixie)`.

## Supported capture modes

Read-only `v4l2-ctl --list-formats-ext -d /dev/video0` result:

| Pixel format | Resolutions | Frame rates |
|---|---|---|
| YUYV 4:2:2 | 640×480, 352×288, 320×240, 176×144, 160×120 | 5, 10, 15, 30 fps |
| Motion-JPEG | 640×480, 352×288, 320×240, 176×144, 160×120 | 5, 15, 30, 60 fps |

Notes:

- MJPG does not advertise 10 fps; use 15 fps capture and throttle processing to 10–15 messages/s.
- The tracker defaults to MJPG 640×480 capture and emits about 12 messages/s.
- Current driver-reported default format was YUYV 640×480 at 30 fps.

## Field of view for gaze calibration

Best current estimate: **50–60° horizontal** and **38–45° vertical** at 640×480.

Confidence: **low**. I found no manufacturer or lens datasheet for the exact Arkmicro `18ec:9186` unit, and generic webcam FOV labels are unreliable. Treat this as a starting value only. Product Engineer should calibrate with a measured physical test before final gaze tuning: place a known-width target or face at a known distance, measure where it enters/leaves the frame, and derive horizontal FOV from `2 * atan((width/2) / distance)`.
