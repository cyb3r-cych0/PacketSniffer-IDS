#!/usr/bin/env python3
# packet_server.py
import time
from collections import deque
from threading import Thread
from flask import Flask, jsonify, send_from_directory
from scapy.all import sniff, IP, TCP, UDP, Raw

# keep last N packets
MAX_PACKETS = 200
packets = deque(maxlen=MAX_PACKETS)

app = Flask(__name__, static_folder='static')

def packet_to_dict(pkt):
    d = {
        "time": time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()),
        "summary": pkt.summary()
    }
    try:
        if IP in pkt:
            ip = pkt[IP]
            d.update({
                "src": ip.src,
                "dst": ip.dst,
                "len": ip.len,
                "proto": ip.proto
            })
        if TCP in pkt:
            tcp = pkt[TCP]
            d.update({"sport": tcp.sport, "dport": tcp.dport, "layer": "TCP"})
        elif UDP in pkt:
            udp = pkt[UDP]
            d.update({"sport": udp.sport, "dport": udp.dport, "layer": "UDP"})
        else:
            d.setdefault("layer", "OTHER")
        # if payload modest length, show
        if Raw in pkt:
            payload = pkt[Raw].load
            # keep printable portion, do not expose large raw data
            d["payload_preview"] = repr(payload[:64])
    except Exception as e:
        d["parse_error"] = str(e)
    return d

def sniff_worker(iface=None, filter_expr=None):
    # sniff continuously - callback appends to deque
    def _on_packet(pkt):
        packets.appendleft(packet_to_dict(pkt))
    sniff(prn=_on_packet, store=False, iface=iface, filter=filter_expr)

@app.route('/api/packets')
def api_packets():
    # return the last N packets (client may request small slice)
    return jsonify(list(packets))

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('static', filename)

def start_sniffer_in_thread(iface=None, filter_expr=None):
    t = Thread(target=sniff_worker, kwargs={"iface": iface, "filter_expr": filter_expr}, daemon=True)
    t.start()
    return t

if __name__ == '__main__':
    # optional: set iface or tcp/udp filter
    INTERFACE = None   # e.g. "eth0" or "wlan0", or None for default
    FILTER = None      # e.g. "tcp port 80"
    print("Starting sniffer thread...")
    start_sniffer_in_thread(iface=INTERFACE, filter_expr=FILTER)
    # run Flask app on all interfaces or change host if you want
    app.run(host='0.0.0.0', port=8000, debug=False)
