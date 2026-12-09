# Govee MCP Server

Control Govee smart-home devices from AI assistants through the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/). This lightweight Python server connects MCP-compatible clients to the **Govee cloud API**, providing 13 tools for device discovery, power, brightness, colors, scenes, music modes, and segmented lighting.

Ask your AI assistant things like:

> List my Govee devices, turn on my desk lamp, and set it to soft blue at 50% brightness.

## Features

- Discover devices and their supported capabilities.
- Read device state and available dynamic scenes.
- Turn devices on or off.
- Adjust brightness and RGB colors.
- Control individual segments on compatible RGBIC lights.
- Set scenes, device modes, and music-reactive modes.
- Toggle supported features such as gradients or nightlights.
- Works over stdio with MCP-compatible AI clients.

## Requirements

- Python 3.10 or newer.
- A Govee account with devices set up in the Govee Home app.
- A Govee cloud API key.
- Devices supported by the Govee cloud API.
- An MCP-compatible client, such as CoBots or Claude Desktop.

Available controls depend on each device. For example, a basic bulb cannot use RGBIC segment controls.

## 1. Get a Govee API key

Request a key through the Govee Home app or follow Govee's [developer documentation](https://developer.govee.com/). The key is sent to you after your application is processed.

Keep the key private. Never commit it to GitHub or paste it into public issues.

## 2. Install

```bash
git clone https://github.com/wesgarewal-eng/govee_mcp.git
cd govee_mcp
python -m venv .venv
```

Activate the virtual environment:

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt**

```bat
.venv\Scripts\activate.bat
```

**macOS and Linux**

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## 3. Connect CoBots

Open CoBots' MCP configuration file:

```text
%APPDATA%\CoBots\mcp-servers.json
```

Add the Govee server to the `servers` array. Replace both paths and the placeholder key with your own values:

```json
{
  "version": 1,
  "servers": [
    {
      "id": "govee",
      "name": "govee",
      "defaultOn": true,
      "type": "stdio",
      "command": "C:/path/to/govee_mcp/.venv/Scripts/python.exe",
      "args": [
        "C:/path/to/govee_mcp/govee_mcp_server.py"
      ],
      "env": {
        "GOVEE_API_KEY": "your-govee-api-key"
      }
    }
  ]
}
```

Use absolute paths. On Windows, JSON paths can use forward slashes as shown above. If you already have other MCP servers, add this object without removing them.

Restart CoBots, enable the Govee MCP server if necessary, and start a new chat.

## Alternative: Claude Desktop

Add this to your Claude Desktop MCP configuration:

```json
{
  "mcpServers": {
    "govee": {
      "command": "C:/path/to/govee_mcp/.venv/Scripts/python.exe",
      "args": [
        "C:/path/to/govee_mcp/govee_mcp_server.py"
      ],
      "env": {
        "GOVEE_API_KEY": "your-govee-api-key"
      }
    }
  }
}
```

On macOS or Linux, use the absolute path to `.venv/bin/python` instead. Restart Claude Desktop after editing the file.

## 4. Find your device IDs

Most tools require two values:

- `device_id`: the value called `device` in the API response.
- `sku`: the device model, such as a value beginning with `H`.

Ask your AI assistant:

```text
Use the Govee MCP to list my devices. Show each device's name, device ID, SKU, and supported capabilities.
```

The assistant can normally reuse these values in later commands. You do not need to copy them manually for every request.

## Example prompts

```text
List all my Govee devices.
Turn on the desk lamp.
Turn off every Govee light.
Set my desk lamp to 60% brightness.
Change the desk lamp to blue using RGB 0, 80, 255.
Set segment 3 of my RGBIC strip to red.
Enable the gradient feature on my neon rope.
Show the current state of my desk lamp.
List the dynamic scenes available for my light strip.
Set my compatible light to music mode with automatic colors and 70% sensitivity.
```

For scenes, modes, and segments, start by listing the device capabilities. Valid values vary by model.

## Available tools

| Tool | Purpose |
|---|---|
| `list_devices` | Lists devices, SKUs, IDs, and capabilities. |
| `get_device_state` | Requests a device's current state. |
| `get_dynamic_scenes` | Requests scenes supported by a device. |
| `turn_on_off` | Turns a device on or off. |
| `set_brightness` | Sets brightness from 1–100. |
| `set_color_rgb` | Sets a whole-device RGB color. |
| `toggle_feature` | Toggles a supported feature by instance name. |
| `set_dynamic_scene` | Selects a dynamic scene by numeric value. |
| `set_segment_color` | Sets one RGBIC segment's RGB color. |
| `set_segment_brightness` | Sets one compatible segment's brightness. |
| `set_mode` | Sets a supported device mode. |
| `set_music_mode` | Configures music-reactive animation and sensitivity. |
| `set_work_mode` | Sets work modes on compatible appliances. |

All tools return the Govee API response as formatted JSON.

## Troubleshooting

### `GOVEE_API_KEY environment variable is not set`

Add `GOVEE_API_KEY` to the MCP server's `env` configuration, save the file, and restart the client.

### `ModuleNotFoundError: No module named 'mcp'` or `httpx`

Install dependencies using the same Python interpreter configured for the MCP server:

```bash
path/to/python -m pip install -r requirements.txt
```

Using the virtual environment's absolute Python path avoids most interpreter mismatches.

### The Govee server or tools do not appear

- Check that the JSON configuration is valid.
- Confirm that both file paths are absolute and correct.
- Enable the server in your client's MCP settings.
- Fully restart the client and begin a new conversation.
- Check the client's MCP logs for startup errors.

### Authentication or permission errors

Confirm that the API key is correct and active. Generate a replacement if the key may have been exposed.

### A command is rejected or does nothing

Run `list_devices` and inspect that model's capabilities. Not every Govee device supports scenes, RGB colors, music modes, or segment control. Some state and scene requests may also be unsupported by particular models.

### Requests time out or rate-limit errors occur

Check your internet connection and try again later. This server uses Govee's cloud API, so it requires internet access and is subject to Govee's availability and rate limits.

## Security

The server reads `GOVEE_API_KEY` from its environment. It does not need a key written into the source code.

If you previously shared a script containing your real key, revoke or replace that key through Govee. Removing it from the latest commit does not remove it from Git history.

## Limitations

- Cloud API only; no local/LAN control.
- Device capabilities and segment ranges vary by model.
- Some API endpoints may not support every device.
- Commands and responses require an active internet connection.

## License

MIT. See [LICENSE](LICENSE).
