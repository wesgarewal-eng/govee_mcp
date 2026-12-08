"""
Govee MCP Server — wraps the Govee Public API as MCP tools.
"""
import os, json, uuid
from typing import Any
import httpx
from mcp.server.mcpserver import MCPServer

API_BASE = "https://openapi.api.govee.com"
API_KEY = os.environ.get("GOVEE_API_KEY", "dae4f640-33e3-432a-9071-d8d58b2c45ac")

mcp = MCPServer("Govee Smart Home")


def _headers() -> dict[str, str]:
    if not API_KEY:
        raise RuntimeError("GOVEE_API_KEY environment variable is not set")
    return {"Govee-API-Key": API_KEY, "Content-Type": "application/json"}


def _control(sku: str, device: str, cap_type: str, instance: str, value: Any) -> dict:
    """Send a control command to the Govee API."""
    body = {
        "requestId": str(uuid.uuid4()),
        "payload": {
            "sku": sku,
            "device": device,
            "capability": {"type": cap_type, "instance": instance, "value": value},
        },
    }
    with httpx.Client(base_url=API_BASE, headers=_headers(), timeout=15) as c:
        resp = c.post("/router/api/v1/device/control", json=body)
    resp.raise_for_status()
    return resp.json()


@mcp.tool()
def list_devices() -> str:
    """List all Govee devices and their capabilities."""
    with httpx.Client(base_url=API_BASE, headers=_headers(), timeout=15) as c:
        resp = c.get("/router/api/v1/user/devices")
    resp.raise_for_status()
    return json.dumps(resp.json(), indent=2)


@mcp.tool()
def get_device_state(device_id: str, sku: str) -> str:
    """Get the current state of a device."""
    with httpx.Client(base_url=API_BASE, headers=_headers(), timeout=15) as c:
        resp = c.post("/router/api/v1/device/state", json={"device": device_id, "sku": sku})
    resp.raise_for_status()
    return json.dumps(resp.json(), indent=2)


@mcp.tool()
def get_dynamic_scenes(device_id: str, sku: str) -> str:
    """Get available dynamic scenes for a device."""
    with httpx.Client(base_url=API_BASE, headers=_headers(), timeout=15) as c:
        resp = c.post("/router/api/v1/device/scenes", json={"device": device_id, "sku": sku})
    resp.raise_for_status()
    return json.dumps(resp.json(), indent=2)


@mcp.tool()
def turn_on_off(device_id: str, sku: str, turn_on: bool) -> str:
    """Turn a device on (true) or off (false)."""
    return json.dumps(_control(sku, device_id, "devices.capabilities.on_off", "powerSwitch", 1 if turn_on else 0), indent=2)


@mcp.tool()
def set_brightness(device_id: str, sku: str, brightness: int) -> str:
    """Set brightness (1-100)."""
    return json.dumps(_control(sku, device_id, "devices.capabilities.range", "brightness", max(1, min(100, brightness))), indent=2)


@mcp.tool()
def set_color_rgb(device_id: str, sku: str, red: int, green: int, blue: int) -> str:
    """Set color via RGB (0-255 each)."""
    rgb = max(0, min(16777215, (red << 16) | (green << 8) | blue))
    return json.dumps(_control(sku, device_id, "devices.capabilities.color_setting", "colorRgb", rgb), indent=2)


@mcp.tool()
def toggle_feature(device_id: str, sku: str, instance: str, turn_on: bool) -> str:
    """Toggle a feature: gradientToggle, oscillationToggle, nightlightToggle, etc."""
    return json.dumps(_control(sku, device_id, "devices.capabilities.toggle", instance, 1 if turn_on else 0), indent=2)


@mcp.tool()
def set_dynamic_scene(device_id: str, sku: str, scene_value: int) -> str:
    """Set a dynamic scene by value (use list_devices to see available values)."""
    return json.dumps(_control(sku, device_id, "devices.capabilities.dynamic_scene", "lightScene", scene_value), indent=2)


@mcp.tool()
def set_segment_color(device_id: str, sku: str, segment: int, red: int, green: int, blue: int) -> str:
    """Set color of one segment on an RGBIC strip (segments 0-14)."""
    rgb = max(0, min(16777215, (red << 16) | (green << 8) | blue))
    return json.dumps(_control(sku, device_id, "devices.capabilities.segment_color_setting", "segmentedColorRgb",
                                {"segment": [segment], "rgb": rgb}), indent=2)


@mcp.tool()
def set_segment_brightness(device_id: str, sku: str, segment: int, brightness: int) -> str:
    """Set brightness of one segment on an RGBIC strip (segments 0-14)."""
    return json.dumps(_control(sku, device_id, "devices.capabilities.segment_color_setting", "segmentedBrightness",
                                {"segment": [segment], "brightness": max(1, min(100, brightness))}), indent=2)


@mcp.tool()
def set_mode(device_id: str, sku: str, instance: str, mode_value: int) -> str:
    """Set a device mode by value. Use list_devices to see available mode options and their values.

    Common instances: fanSpeed, gearMode, nightlightScene, presetScene.
    """
    return json.dumps(_control(sku, device_id, "devices.capabilities.mode", instance, mode_value), indent=2)


@mcp.tool()
def set_music_mode(device_id: str, sku: str, music_mode: int, sensitivity: int = 50, auto_color: bool = True, red: int = 0, green: int = 0, blue: int = 0) -> str:
    """Set music-reactive animation mode. Makes lights pulse/animate to sound.

    Args:
        device_id: The device MAC/ID
        sku: The product SKU
        music_mode: Mode value from device capabilities (0=Waves, 1=Sound Wave, 2=Energic, 3=Rhythm, 4=Separation, etc.)
        sensitivity: 0-100, how reactive to sound (default 50)
        auto_color: True to auto-cycle colors, False to use fixed RGB
        red: Red 0-255 (used only if auto_color is False)
        green: Green 0-255 (used only if auto_color is False)
        blue: Blue 0-255 (used only if auto_color is False)
    """
    rgb = max(0, min(16777215, (red << 16) | (green << 8) | blue))
    return json.dumps(_control(sku, device_id, "devices.capabilities.music_setting", "musicMode", {
        "musicMode": music_mode,
        "sensitivity": max(0, min(100, sensitivity)),
        "autoColor": 1 if auto_color else 0,
        "rgb": rgb,
    }), indent=2)


@mcp.tool()
def set_work_mode(device_id: str, sku: str, work_mode: int, mode_value: int = 0) -> str:
    """Set the working mode of a device (heater, purifier, etc). Use list_devices to see available options."""
    return json.dumps(_control(sku, device_id, "device.capabilities.work_mode", "workMode",
                                {"workMode": work_mode, "modeValue": mode_value}), indent=2)


def main() -> None:
    if not API_KEY:
        print("ERROR: GOVEE_API_KEY not set")
        raise SystemExit(1)
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()