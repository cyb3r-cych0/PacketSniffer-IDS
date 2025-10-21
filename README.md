# IDS - Live Packet Viewer (PacketSniffer-IDS)

A small, local IDS-style packet sniffer that captures recent packets with Scapy and serves a simple web UI with Flask.

## Project overview

- ids_packet_server.py — main server (runs Scapy sniffer in background thread and exposes a Flask API + UI).
- requirements.txt — Python dependencies.
- static/index.html — web UI served by Flask.

The server captures recent packets into an in-memory deque and exposes them via `/api/packets`; the UI polls this endpoint.

## Required files / suggested structure

Project root (example)
```
PacketSniffer-IDS/
├── ids_packet_server.py
├── requirements.txt
├── README.md
└── static/
    └── index.html
```

Ensure `ids_packet_server.py`, `requirements.txt`, and the `static/` folder with `index.html` exist at the repository root.

## Prerequisites

- Linux or macOS (raw sockets require privileges — Linux instructions shown).
- Python 3.10+ (use system python or virtualenv). Adjust if your code requires a different minor version.
- pip.

Capturing packets requires raw socket privileges. You can either run the app as root (not recommended) or grant capabilities to the Python interpreter binary used by your venv.

## Installation (recommended)

From the project root:

1. Create and activate a virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

3. Grant raw socket capability to the interpreter (preferred to avoid running as root).
Replace the interpreter path if not using the venv default:
```bash
sudo setcap cap_net_raw+eip "$(readlink -f .venv/bin/python)"
```
Alternatively, run the server with sudo (less preferred):
```bash
sudo python3 ids_packet_server.py
```

## Configuration

Open `ids_packet_server.py` and look for configurable variables near the top, e.g.:
```py
INTERFACE = None   # e.g. "eth0" or "wlan0"
FILTER = None      # e.g. "tcp port 80"
PORT = 8000
MAX_PACKETS = 500  # size of in-memory buffer
```
Edit these values to change capture interface, BPF filter, HTTP port, and buffer size.

If you prefer to pass values via environment variables or CLI, either:
- Add simple parsing to `ids_packet_server.py` to read `os.environ` or `argparse` arguments; or
- Edit the file before launching.

## Running the server

From project root with the virtualenv active:
```bash
# if you've given cap_net_raw to the venv python
python3 ids_packet_server.py

# OR, if you didn't give capabilities
sudo python3 ids_packet_server.py
```

Default behavior:
- Starts Scapy sniff loop in a background daemon thread.
- Runs Flask on 0.0.0.0:8000 (or the PORT value configured in `ids_packet_server.py`).

Access:
- Web UI: http://localhost:8000/
- API: http://localhost:8000/api/packets  (returns JSON list of recent packets)

## Example systemd unit

Create `/etc/systemd/system/packetsniffer.service` (adjust paths and user):

```ini
[Unit]
Description=PacketSniffer-IDS
After=network.target

[Service]
Type=simple
WorkingDirectory=~/PacketSniffer-IDS
ExecStart=~/PacketSniffer-IDS/.venv/bin/python ~/PacketSniffer-IDS/ids_packet_server.py
Restart=on-failure
User=user
AmbientCapabilities=CAP_NET_RAW

[Install]
WantedBy=multi-user.target
```

Notes:
- Using `AmbientCapabilities=CAP_NET_RAW` requires systemd support and correct user privileges.
- Alternatively grant capability directly to the venv python binary and omit AmbientCapabilities.

Reload and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now packetsniffer.service
sudo journalctl -u packetsniffer.service -f
```

## Troubleshooting

- Permission denied when sniffing:
  - Grant `cap_net_raw` to the Python interpreter (see above), or run with `sudo`.
- Flask port already in use:
  - Edit `PORT` in `ids_packet_server.py` or stop the conflicting service.
- Scapy import or runtime errors:
  - Ensure dependencies installed in the active Python environment: `pip install -r requirements.txt`.
  - Confirm you ran the pip from the same Python interpreter as you will run the app.
- No packets appear:
  - Verify `INTERFACE` is correct and the interface is up.
  - Remove/filter BPF settings temporarily (set `FILTER = None`) to capture everything.

## Security considerations

- Do not expose this app publicly without adding authentication and access controls.
- Running network capture tools can reveal sensitive traffic. Limit usage to environments where you have authorization.

## Testing & development tips

- Use `tcpdump` or `tshark` to verify traffic on the chosen interface while testing.
- Add logging statements in `ids_packet_server.py` to trace packet parsing and API activity.
- Consider adding a CLI wrapper that accepts `--interface`, `--filter`, and `--port` and writes them into runtime config.

## Contributing / pushing to GitHub

- Keep `requirements.txt` up-to-date: `pip freeze > requirements.txt` (but prefer to list minimal required packages).
- Add tests or basic validation where possible.
- Commit and push:
```bash
git add .
git commit -m "Add README and usage instructions"
git push origin main
```

## Files referenced in this README

- ids_packet_server.py
- requirements.txt
- static/index.html
