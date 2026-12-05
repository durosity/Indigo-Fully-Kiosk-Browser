#! /usr/bin/env python
# -*- coding: utf-8 -*-
# Fully Kiosk Browser Plugin
# Author: Durosity

import time
from datetime import datetime

import indigo
import requests

# Constants
DEFAULT_POLL_INTERVAL = 60  # seconds
DEFAULT_PORT          = "2323"
REQUEST_TIMEOUT       = 10  # seconds


def log(message, level="INFO"):
    indigo.server.log(f"[{datetime.now().strftime('%H:%M:%S')}] {message}", level=level)


class Plugin(indigo.PluginBase):

    def __init__(self, plugin_id, plugin_display_name, plugin_version, plugin_prefs):
        super(Plugin, self).__init__(plugin_id, plugin_display_name, plugin_version, plugin_prefs)
        self.debug            = plugin_prefs.get("showDebugInfo", False)
        self.update_frequency = float(plugin_prefs.get("updateFrequency", DEFAULT_POLL_INTERVAL))

    def startup(self):
        log("Fully Kiosk Browser Plugin starting up")

    def shutdown(self):
        log("Fully Kiosk Browser Plugin shutting down")

    def runConcurrentThread(self):
        try:
            while True:
                for dev in indigo.devices.iter("self"):
                    if not dev.enabled:
                        continue
                    self.update_device(dev)
                self.sleep(self.update_frequency)
        except self.StopThread:
            pass

    def validateDeviceConfigUi(self, values_dict, type_id, dev_id):
        errors_dict = indigo.Dict()

        if not values_dict.get("address", ""):
            errors_dict["address"] = "IP address or hostname required"
        if not values_dict.get("password", ""):
            errors_dict["password"] = "Password required"

        port = values_dict.get("port", "")
        if port:
            try:
                port_num = int(port)
                if port_num < 1 or port_num > 65535:
                    errors_dict["port"] = "Port must be between 1 and 65535"
            except ValueError:
                errors_dict["port"] = "Port must be a number"

        if len(errors_dict) > 0:
            return False, values_dict, errors_dict
        return True, values_dict

    def deviceStartComm(self, dev):
        log(f"Starting device: {dev.name}")
        dev.stateListOrDisplayStateIdChanged()
        self.update_device(dev)

    def deviceStopComm(self, dev):
        log(f"Stopping device: {dev.name}")

    def _build_params(self, dev, command, extra=None):
        """Build the params dict for a Fully REST call (password gets URL-encoded by requests)."""
        params = {
            "cmd":      command,
            "password": dev.pluginProps.get("password", ""),
            "type":     "json",
        }
        if extra:
            params.update(extra)
        return params

    def _base_url(self, dev):
        address = dev.pluginProps.get("address", "")
        port    = dev.pluginProps.get("port", DEFAULT_PORT) or DEFAULT_PORT
        return f"http://{address}:{port}/"

    def update_device(self, dev):
        """Update device states from Fully Kiosk Browser API."""
        try:
            address  = dev.pluginProps.get("address", "")
            password = dev.pluginProps.get("password", "")

            if not address or not password:
                log(f"Device {dev.name} missing address or password", level="WARNING")
                dev.updateStateOnServer("status", "Configuration Error")
                dev.updateStateImageOnServer(indigo.kStateImageSel.SensorOff)
                return

            params = self._build_params(dev, "deviceInfo")

            if self.debug:
                log(f"Polling {dev.name} at {address}")

            response = requests.get(self._base_url(dev), params=params, timeout=REQUEST_TIMEOUT)

            if response.status_code != 200:
                log(f"Failed to get device info from {dev.name}: HTTP {response.status_code}", level="WARNING")
                dev.updateStateOnServer("status", f"HTTP Error {response.status_code}")
                dev.updateStateImageOnServer(indigo.kStateImageSel.SensorOff)
                return

            data = response.json()

            # Fully's deviceInfo response does NOT contain a status flag — it returns
            # the device data directly. A statustext field only appears on error.
            if "statustext" in data and not data.get("appVersionName"):
                error_msg = data.get("statustext", "Unknown error")
                log(f"API error from {dev.name}: {error_msg}", level="WARNING")
                dev.updateStateOnServer("status", f"API Error: {error_msg}")
                dev.updateStateImageOnServer(indigo.kStateImageSel.SensorOff)
                return

            # Update all states
            states_list = [
                {"key": "status",                "value": "Online"},
                {"key": "batteryLevel",          "value": int(data.get("batteryLevel", 0) or 0)},
                {"key": "batteryCharging",       "value": bool(data.get("isPlugged", False))},
                {"key": "screenOn",              "value": bool(data.get("screenOn", False))},
                {"key": "screenBrightness",      "value": int(data.get("screenBrightness", 0) or 0)},
                {"key": "currentUrl",            "value": data.get("currentPage", "") or ""},
                {"key": "kioskMode",             "value": bool(data.get("kioskMode", False))},
                {"key": "appVersion",            "value": data.get("appVersionName", "Unknown") or "Unknown"},
                {"key": "androidVersion",        "value": data.get("androidVersion", "Unknown") or "Unknown"},
                {"key": "deviceModel",           "value": data.get("deviceModel", "Unknown") or "Unknown"},
                {"key": "deviceName",            "value": data.get("deviceName", "Unknown") or "Unknown"},
                {"key": "ipAddress",             "value": data.get("ip4", "Unknown") or "Unknown"},
                {"key": "macAddress",            "value": data.get("mac", "Unknown") or "Unknown"},
                {"key": "wifiSignalLevel",       "value": int(data.get("wifiSignalLevel", 0) or 0)},
                {"key": "ramFreeMemory",         "value": int(data.get("ramFreeMemory", 0) or 0)},
                {"key": "ramTotalMemory",        "value": int(data.get("ramTotalMemory", 0) or 0)},
                {"key": "internalStorageFree",   "value": int(data.get("internalStorageFreeSpace", 0) or 0)},
                {"key": "internalStorageTotal",  "value": int(data.get("internalStorageTotalSpace", 0) or 0)},
                {"key": "lastAppStart",          "value": str(data.get("lastAppStart", "") or "")},
                {"key": "kioskLocked",           "value": bool(data.get("kioskLocked", False))},
                {"key": "pluggedAC",             "value": bool(data.get("pluggedAC", False))},
                {"key": "pluggedUSB",            "value": bool(data.get("pluggedUSB", False))},
                {"key": "pluggedWireless",       "value": bool(data.get("pluggedWireless", False))},
            ]

            dev.updateStatesOnServer(states_list)

            # Update device image based on screen state
            if data.get("screenOn", False):
                dev.updateStateImageOnServer(indigo.kStateImageSel.SensorOn)
            else:
                dev.updateStateImageOnServer(indigo.kStateImageSel.SensorOff)

            if self.debug:
                log(f"Successfully updated {dev.name}")

        except requests.exceptions.Timeout:
            log(f"Timeout connecting to {dev.name}", level="WARNING")
            dev.updateStateOnServer("status", "Timeout")
            dev.updateStateImageOnServer(indigo.kStateImageSel.SensorOff)
        except requests.exceptions.ConnectionError:
            log(f"Connection error to {dev.name}", level="WARNING")
            dev.updateStateOnServer("status", "Connection Error")
            dev.updateStateImageOnServer(indigo.kStateImageSel.SensorOff)
        except Exception as e:
            log(f"Error updating {dev.name}: {str(e)}", level="ERROR")
            dev.updateStateOnServer("status", f"Error: {str(e)}")
            dev.updateStateImageOnServer(indigo.kStateImageSel.SensorOff)

    def send_command(self, dev, command, extra=None):
        """Send a command to Fully Kiosk Browser."""
        try:
            address  = dev.pluginProps.get("address", "")
            password = dev.pluginProps.get("password", "")

            if not address or not password:
                log(f"Device {dev.name} missing address or password", level="WARNING")
                return False

            params = self._build_params(dev, command, extra)

            if self.debug:
                log(f"Sending command to {dev.name}: {command}")

            response = requests.get(self._base_url(dev), params=params, timeout=REQUEST_TIMEOUT)

            if response.status_code != 200:
                log(f"Failed to send command to {dev.name}: HTTP {response.status_code}", level="WARNING")
                return False

            # Command responses return a small JSON object with a status flag.
            try:
                data = response.json()
            except ValueError:
                # Some commands return plain text — treat 200 as success.
                log(f"Command '{command}' sent to {dev.name}")
                time.sleep(1)
                self.update_device(dev)
                return True

            if data.get("status", "") == "OK" or data.get("status") is True:
                log(f"Command '{command}' sent successfully to {dev.name}")
                time.sleep(1)
                self.update_device(dev)
                return True
            else:
                log(f"Command '{command}' failed on {dev.name}: {data.get('statustext', 'Unknown error')}", level="WARNING")
                return False

        except requests.exceptions.Timeout:
            log(f"Timeout sending command '{command}' to {dev.name}", level="WARNING")
            return False
        except requests.exceptions.ConnectionError:
            log(f"Connection error sending command '{command}' to {dev.name}", level="WARNING")
            return False
        except Exception as e:
            log(f"Error sending command to {dev.name}: {str(e)}", level="ERROR")
            return False

    # ----- Action callbacks -----
    def screen_on(self, plugin_action, dev):
        self.send_command(dev, "screenOn")

    def screen_off(self, plugin_action, dev):
        self.send_command(dev, "screenOff")

    def load_url(self, plugin_action, dev):
        url = plugin_action.props.get("url", "")
        if url:
            self.send_command(dev, "loadURL", {"url": url})
        else:
            log(f"No URL specified for {dev.name}", level="WARNING")

    def set_brightness(self, plugin_action, dev):
        brightness = plugin_action.props.get("brightness", "128")
        self.send_command(dev, "setScreenBrightness", {"brightness": brightness})

    def start_screensaver(self, plugin_action, dev):
        self.send_command(dev, "startScreensaver")

    def stop_screensaver(self, plugin_action, dev):
        self.send_command(dev, "stopScreensaver")

    def text_to_speech(self, plugin_action, dev):
        text = plugin_action.props.get("text", "")
        if text:
            self.send_command(dev, "textToSpeech", {"text": text})
        else:
            log(f"No text specified for TTS on {dev.name}", level="WARNING")

    def play_sound(self, plugin_action, dev):
        url = plugin_action.props.get("url", "")
        if url:
            self.send_command(dev, "playSound", {"url": url})
        else:
            log(f"No sound URL specified for {dev.name}", level="WARNING")

    def set_volume(self, plugin_action, dev):
        volume = plugin_action.props.get("volume", "50")
        stream = plugin_action.props.get("stream", "3")  # 3 = media stream
        self.send_command(dev, "setAudioVolume", {"level": volume, "stream": stream})

    def restart_app(self, plugin_action, dev):
        self.send_command(dev, "restartApp")

    def reboot_device(self, plugin_action, dev):
        self.send_command(dev, "rebootDevice")

    def enable_kiosk_mode(self, plugin_action, dev):
        self.send_command(dev, "lockKiosk")

    def disable_kiosk_mode(self, plugin_action, dev):
        self.send_command(dev, "unlockKiosk")

    def refresh_device(self, plugin_action, dev):
        log(f"Manually refreshing {dev.name}")
        self.update_device(dev)

    def closedPrefsConfigUi(self, values_dict, user_cancelled):
        if not user_cancelled:
            self.debug            = values_dict.get("showDebugInfo", False)
            self.update_frequency = float(values_dict.get("updateFrequency", DEFAULT_POLL_INTERVAL))
            log("Plugin preferences updated")
