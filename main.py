"""CSEN B403 ESP32 Wi-Fi project (MicroPython 1.29.0+, original ESP32).
Only one Python file and one HTML file are uploaded to the board.
"""

import socket
import select
import time
import json
import gc

# STEP 1: Change these three settings for your team.
TEAM_NUMBER = "01"                         # Example: team 7 -> "07"
WIFI_PASSWORD = "ChangeMe123!"              # 8-63 characters
ALLOWED_MACS = [                            # Add the Wi-Fi MACs of your devices
    # "AA:BB:CC:DD:EE:FF",
]

# STEP 2: These variables hold the state shared by ALL clients.
allowed = set(mac.upper() for mac in ALLOWED_MACS)
led_state = "off"
touches = 0
finger_down = False
released = 0
baseline = 0
last_touch_check = 0
page = ""
ap = None
led = None
touch_pad = None


def register_mac(mac):
    """Use in the USB REPL after Ctrl+C to register the TA's phone."""
    mac = mac.strip().upper().replace("-", ":")
    parts = mac.split(":")
    if len(parts) != 6 or any(len(p) != 2 or
                             any(c not in "0123456789ABCDEF" for c in p)
                             for p in parts):
        raise ValueError("Enter MAC like AA:BB:CC:DD:EE:FF")
    if mac not in allowed:
        with open("allowed_macs.txt", "a") as f:
            f.write(mac + "\n")
        allowed.add(mac)
    print("Registered:", mac)


def read_saved_macs():
    # Previously registered phones stay registered after a restart.
    try:
        with open("allowed_macs.txt") as f:
            for line in f:
                mac = line.strip().upper()
                if mac:
                    allowed.add(mac)
    except OSError:
        pass


def mac_text(raw):
    # Example: b'\x11\x22...' becomes '11:22:33:44:55:66'.
    if not isinstance(raw, (bytes, bytearray)) or len(raw) != 6:
        return None
    return ":".join("%02X" % x for x in raw)


def connected_clients():
    """Get verified MAC/IP pairs reported by the ESP32 Wi-Fi driver."""
    result = []
    for station in ap.status("stations"):
        mac = mac_text(station[0])
        # IMPORTANT: MicroPython 1.29.0+ on the original ESP32 is needed.
        ip = station[1] if len(station) > 1 and isinstance(station[1], str) else None
        if mac:
            result.append({"mac": mac, "ip": ip, "allowed": mac in allowed})
    return result


def find_mac(ip):
    # Never trust a MAC supplied by the browser: look it up from the ESP32.
    for device in connected_clients():
        if device["ip"] == ip:
            return device["mac"]
    return None                              # Unknown clients are DENIED.


def check_touch():
    """Read GPIO 4 every 100ms; count once per finger press, not every sample."""
    global touches, finger_down, released, last_touch_check, baseline
    now = time.ticks_ms()
    if time.ticks_diff(now, last_touch_check) < 100:
        return
    last_touch_check = now
    reading = touch_pad.read()
    change = abs(reading - baseline)
    if not finger_down and change > baseline * 0.30:
        touches += 1
        finger_down = True
        released = 0
        print("TOUCH:", touches)
    elif finger_down:
        if change < baseline * 0.15:
            released += 1
            if released >= 2:
                finger_down = False
        else:
            released = 0
    elif change < baseline * 0.15:
        # Slowly adapt to temperature/humidity changes when not touched.
        baseline = (99 * baseline + reading) // 100


def make_response(code, body, content_type="application/json"):
    """Build an HTTP response with the required status code."""
    reasons = {200: "OK", 400: "Bad Request", 403: "Forbidden", 404: "Not Found"}
    if isinstance(body, str):
        body = body.encode("utf-8")
    header = ("HTTP/1.1 %d %s\r\n"
              "Content-Type: %s; charset=utf-8\r\n"
              "Content-Length: %d\r\n"
              "Cache-Control: no-store\r\n"
              "Connection: close\r\n\r\n") % (code, reasons[code], content_type, len(body))
    return header.encode("utf-8") + body


def handle_request(method, path, body, mac):
    """Check permission first, then choose which URL was requested."""
    global led_state

    if mac not in allowed:                   # Also denies mac=None
        own_mac = mac or "UNKNOWN"
        if path.startswith("/api/"):
            return 403, json.dumps({"error": "Forbidden", "mac": own_mac}), "application/json"
        forbidden = ("<h1>403 Forbidden</h1><p>Unregistered device.</p>"
                     "<p>Your MAC: <b>" + own_mac + "</b></p>")
        return 403, forbidden, "text/html"

    if method == "GET" and path in ("/", "/index.html"):
        return 200, page, "text/html"
    if method == "GET" and path == "/api/status":
        return 200, json.dumps({"led": led_state, "touches": touches}), "application/json"
    if method == "GET" and path == "/api/clients":
        return 200, json.dumps(connected_clients()), "application/json"
    if method == "POST" and path == "/api/led":
        try:
            data = json.loads(body.decode("utf-8"))
            state = data.get("state") if isinstance(data, dict) else None
        except (ValueError, UnicodeError, TypeError):
            state = None
        if state not in ("on", "off"):
            return 400, '{"error":"Invalid JSON or state"}', "application/json"
        led_state = state
        led.value(1 if state == "on" else 0)   # GPIO 2: original ESP32, active-high LED
        return 200, json.dumps({"led": led_state}), "application/json"
    return 404, '{"error":"Not found"}', "application/json"


def parse_request(buffer):
    """Return None until full request arrives, otherwise (method, path, body).
    Return ('BAD', '/', b'') for an invalid HTTP request.
    """
    if len(buffer) > 4096:
        return "BAD", "/", b""
    end = buffer.find(b"\r\n\r\n")
    if end == -1:
        return None                            # Wait for the rest of the headers.
    try:
        lines = buffer[:end].decode("utf-8").split("\r\n")
        first = lines[0].split()
        if len(first) != 3 or not first[2].startswith("HTTP/1."):
            return "BAD", "/", b""
        method, path = first[0], first[1].split("?", 1)[0]
        if not path.startswith("/"):
            return "BAD", "/", b""
        body_size = None
        for line in lines[1:]:
            if ":" not in line:
                return "BAD", "/", b""
            name, value = line.split(":", 1)
            if name.strip().lower() == "content-length":
                if body_size is not None:
                    return "BAD", path, b""
                body_size = int(value.strip())
        if body_size is None:
            if method == "POST":
                return "BAD", path, b""
            body_size = 0
        if body_size < 0 or body_size > 512:
            return "BAD", path, b""
        start = end + 4
        if len(buffer) < start + body_size:
            return None                        # Wait for the rest of the JSON body.
        return method, path, buffer[start:start + body_size]
    except (ValueError, UnicodeError):
        return "BAD", "/", b""


def serve():
    """One short event loop serves many clients without threads or classes."""
    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", 80))
    server.listen(6)
    server.setblocking(False)
    poller = select.poll()
    poller.register(server, select.POLLIN)
    clients = {}                              # socket -> request/response data
    print("Open http://192.168.4.1 on an allowed device")
    print("For TA registration: Ctrl+C, register_mac('AA:BB:CC:DD:EE:FF'), serve()")

    def close_client(client):
        try:
            poller.unregister(client)
        except (OSError, KeyError):
            pass
        try:
            client.close()
        except OSError:
            pass
        clients.pop(client, None)

    last_gc = time.ticks_ms()
    try:
        while True:
            for client, event in poller.poll(50):
                if client is server:
                    try:
                        new_client, address = server.accept()
                        new_client.setblocking(False)
                        if len(clients) >= 8:
                            new_client.close()
                            continue
                        clients[new_client] = {"ip": address[0], "data": b"",
                                               "out": None, "last": time.ticks_ms()}
                        poller.register(new_client, select.POLLIN)
                    except OSError:
                        pass
                    continue

                if client not in clients:
                    continue
                info = clients[client]
                if event & (select.POLLERR | select.POLLHUP):
                    close_client(client)
                    continue
                if event & select.POLLIN:
                    try:
                        piece = client.recv(1024)
                        if not piece:
                            close_client(client)     # Client disconnected early.
                            continue
                        info["data"] += piece
                        info["last"] = time.ticks_ms()
                        request = parse_request(info["data"])
                        if request is None:
                            continue
                        method, path, body = request
                        mac = find_mac(info["ip"])
                        if method == "BAD" and mac in allowed:
                            code, result, kind = 400, '{"error":"Bad request"}', "application/json"
                        else:
                            code, result, kind = handle_request(method, path, body, mac)
                        print("%s IP=%s MAC=%s PATH=%s STATUS=%d" % (
                            "ALLOW" if mac in allowed else "DENY",
                            info["ip"], mac or "UNKNOWN", path, code))
                        info["out"] = make_response(code, result, kind)
                        poller.modify(client, select.POLLOUT)
                    except OSError:
                        close_client(client)         # Error on ONE client, not server.
                elif event & select.POLLOUT:
                    try:
                        sent = client.send(info["out"][:1024])
                        if sent <= 0:
                            close_client(client)
                        else:
                            info["out"] = info["out"][sent:]
                            if not info["out"]:
                                close_client(client)
                    except OSError as error:
                        # EAGAIN = 11: nonblocking socket needs another turn.
                        if error.args and error.args[0] == 11:
                            continue
                        close_client(client)

            check_touch()
            now = time.ticks_ms()
            for client, info in list(clients.items()):
                if time.ticks_diff(now, info["last"]) > 3000:
                    close_client(client)             # Incomplete requests time out.
            if time.ticks_diff(now, last_gc) > 10000:
                gc.collect()
                last_gc = now
    finally:
        for client in list(clients):
            close_client(client)
        poller.unregister(server)
        server.close()


def start():
    """Prepare hardware and Wi-Fi, then start the server."""
    global ap, led, touch_pad, baseline, page, last_touch_check
    import network
    from machine import Pin, TouchPad

    if len(WIFI_PASSWORD) < 8:
        raise ValueError("Wi-Fi password must have at least 8 characters")
    read_saved_macs()
    led = Pin(2, Pin.OUT)                      # Built-in LED
    led.value(0)
    touch_pad = TouchPad(Pin(4))               # Attach jumper wire to GPIO 4
    print("Do not touch the wire: calibrating...")
    readings = []
    for _ in range(15):
        readings.append(touch_pad.read())
        time.sleep_ms(70)
    baseline = sum(readings) // len(readings)
    if baseline <= 0:
        raise ValueError("Touch calibration failed")
    last_touch_check = time.ticks_ms()

    with open("index.html") as f:
        page = f.read()

    ap = network.WLAN(network.WLAN.IF_AP)
    ap.active(False)
    ap.config(ssid="CN-Team" + TEAM_NUMBER, key=WIFI_PASSWORD,
              security=network.WLAN.SEC_WPA2, max_clients=6)
    ap.active(True)
    ap.ifconfig(("192.168.4.1", "255.255.255.0", "192.168.4.1", "192.168.4.1"))
    print("Wi-Fi:", "CN-Team" + TEAM_NUMBER)
    print("IP:", ap.ifconfig()[0])
    print("Connected:", ap.status("stations"))
    serve()


if __name__ == "__main__":
    start()
