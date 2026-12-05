# Fully Kiosk Browser Plugin for Indigo

An [Indigo Domotics](https://www.indigodomo.com/) plugin for monitoring and controlling Android devices running [Fully Kiosk Browser](https://www.fully-kiosk.com/) via its local Remote Admin REST API.

Useful if you've got an Android tablet (or two) mounted on the wall running a Fully Kiosk dashboard and want Indigo to know about its battery state, control its screen, push URLs to it, or have it speak via TTS when something happens in the house.

## Features

- Battery level, charging state, and power source monitoring (AC / USB / wireless)
- Screen on/off control and brightness adjustment
- Load arbitrary URLs on the kiosk
- Start/stop the screensaver
- Text-to-speech and audio playback from URLs
- Volume control with selectable audio stream (media, alarm, notification, etc.)
- Kiosk mode lock/unlock
- App restart and full device reboot
- Live device info: model, Android version, app version, IP, MAC, WiFi signal, RAM and storage usage

All states are exposed for use in Indigo triggers, schedules, and control pages.

## Requirements

- Indigo 2024.1 or later (Server API 3.0)
- A device running Fully Kiosk Browser (free version is fine for read-only; **Remote Admin is a PLUS feature** required for control commands)
- Remote Admin enabled in Fully Kiosk settings with a password set
- Network access from your Indigo Mac to the Fully Kiosk device on port 2323 (default)

## Installation

1. Download the latest `Fully.Kiosk.Browser.vX.Y.Z.indigoplugin.zip` from the [Releases](../../releases) page
2. Unzip it and double-click `Fully Kiosk Browser.indigoPlugin` to install in Indigo
3. Enable the plugin in **Plugins → Fully Kiosk Browser → Enable**
4. Configure the update frequency (default 60 seconds) in the plugin preferences

## Device Configuration

Create a new device of type **Fully Kiosk Browser** and provide:

| Field | Description |
| --- | --- |
| IP Address or Hostname | The local IP of your Android device (use a static reservation) |
| Port | Fully's Remote Admin port (default `2323`) |
| Remote Admin Password | The password you set in Fully Kiosk → Settings → Remote Administration |

The password field is masked in the UI. Note that the Fully Kiosk REST API itself transmits the password in plain HTTP — only run this on a trusted local network.

## Available Actions

| Action | Notes |
| --- | --- |
| Turn Screen On / Off | |
| Set Screen Brightness | 0-255 |
| Start / Stop Screensaver | |
| Load URL | Push a URL to the kiosk browser |
| Text to Speech | Speak arbitrary text |
| Play Sound | Play a sound file from a URL |
| Set Volume | 0-100, with selectable audio stream |
| Enable / Disable Kiosk Mode | Lock/unlock the kiosk |
| Restart Fully Kiosk App | |
| Reboot Device | Full Android reboot |
| Refresh Device Status | Force an immediate poll |

## Device States

Every device exposes the following states for use in triggers and control pages:

- `status` — overall connection status (Online, Timeout, Connection Error, etc.)
- `batteryLevel` — battery percentage (also the UI display state)
- `batteryCharging`, `pluggedAC`, `pluggedUSB`, `pluggedWireless`
- `screenOn`, `screenBrightness`
- `currentUrl` — the page currently loaded
- `kioskMode`, `kioskLocked`
- `appVersion`, `androidVersion`, `deviceModel`, `deviceName`
- `ipAddress`, `macAddress`, `wifiSignalLevel`
- `ramFreeMemory`, `ramTotalMemory` (MB)
- `internalStorageFree`, `internalStorageTotal` (MB)
- `lastAppStart`

## Troubleshooting

**Status shows "Connection Error"** — Check that the tablet is on the network, the IP hasn't changed (use a DHCP reservation), and Remote Admin is enabled in Fully Kiosk settings.

**Status shows "Timeout"** — The tablet may be asleep or the screen-off behaviour is killing Fully. In Fully Kiosk settings under **Web Auto Reload & Screensaver**, check the "Keep Screen On" and motion detection options. Some devices kill background apps when the screen is off.

**Commands silently fail** — Enable debug logging in the plugin preferences and re-try the action. The full URL and response will be logged.

**Bad battery / power readings on a non-portable device** — Some devices (e.g. PoE-powered displays without batteries) report odd or constant values. The plugin just surfaces whatever Fully reports.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## License

MIT — see [LICENSE](LICENSE).

## Acknowledgements

Fully Kiosk Browser is a product of [Fully Factory GmbH](https://www.fully-kiosk.com/). This plugin is unaffiliated and is provided as-is.
