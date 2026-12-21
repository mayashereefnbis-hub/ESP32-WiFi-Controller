# CSEN B403 — ESP32 Wi-Fi Controller 

**An implementation of the Nov 26, 2026 course project.**

Only **two files** are uploaded to the ESP32: `main.py` and `index.html`. The program uses named functions instead of classes, but still includes the socket polling needed to support multiple connected clients and incomplete requests.

## What the project does

1. Creates a WPA2 access point named `CN-TeamNN` (`NN` = team number).
2. Gives connected devices IP addresses using the ESP32's built-in DHCP service.
3. Runs your own TCP socket server on **port 80**.
4. Serves a mobile-friendly webpage at **http://192.168.4.1/**.
5. Turns the onboard LED on GPIO 2 on/off via `POST /api/led`.
6. Counts touches on a wire attached to GPIO 4 using capacitive touch, showing the total since startup.
7. Refreshes each phone's display every 500ms, so both phones see the same state.
8. Uses the ESP32-reported Wi-Fi **MAC/IP association**, not a browser-supplied MAC address, to allow/deny devices.
9. Lists each connected device's MAC address, IP address, and whether it is allowed.
10. Handles malformed HTTP/JSON and broken clients without stopping the server.

## Requirements and what you need

- **Original ESP32 development board**, with touch-capable GPIO 4 and onboard GPIO 2 LED. Note: not all ESP32 variants support `machine.TouchPad` or have an LED at GPIO 2.
- MicroPython **1.29.0 or newer**, **ESP32_GENERIC** firmware suitable for your actual board.
- Thonny IDE, USB **data** cable, one jumper wire (optional aluminum foil on wire tip).
- Two phones and one laptop. All three must be connected to the ESP32 Wi-Fi.
- The Wi-Fi network has **no internet** by design. Your phone may say “connected without internet”; stay connected.

## Set up: exact steps in Thonny (Windows)

1. Install Thonny from https://thonny.org/.
2. Attach the ESP32 to your laptop using a USB data cable.
3. In Thonny, select **Run → Configure interpreter → MicroPython (ESP32)** and its COM port.
4. Install MicroPython **v1.29.0 or newer** for your specific ESP32 board.
5. Open `main.py`. Change the **three settings at the top**:

   ```python
   TEAM_NUMBER = "07"                # replace with YOUR team number
   WIFI_PASSWORD = "ChooseASecret123"
   ALLOWED_MACS = [
       "AA:BB:CC:DD:EE:FF",          # example: team phone 1
       "11:22:33:44:55:66",          # example: team phone 2
       "77:88:99:AA:BB:CC",          # example: laptop for TA curl
   ]
   ```

   The addresses above are fake examples; replace every address with the actual MAC used on the `CN-TeamNN` network. If the list is empty, the dashboard/API correctly **deny everyone**.

6. In Thonny, **File → Save as → MicroPython device**, name the Python file `main.py`.
7. Open `index.html`, **Save as → MicroPython device** with name `index.html`.
8. Press the ESP32 reset/EN button. Watch the Thonny Shell for `Wi-Fi: CN-Team07`, `IP: 192.168.4.1`, and the URL.
9. On both phones and the laptop, join your ESP32 SSID and enter your password. Open **http://192.168.4.1/** from an allowed phone.
10. Press Power ON/OFF and touch the GPIO 4 wire. Test from the other phone simultaneously.

### Private/randomized MAC setting

iPhone: **Settings → Wi-Fi → (i) next to CN-TeamNN → Private Wi-Fi Address → Off or Fixed**. Android: Wi-Fi network details → **Privacy / MAC address type → Use device MAC**. Exact labels differ by phone. Use the actual MAC **for this Wi-Fi network**; private fixed MACs can be used if they remain constant.

### Register the TA's phone during the evaluation

1. TA joins `CN-TeamNN` with the Wi-Fi password.
2. TA opens `http://192.168.4.1/` and sees **403 Forbidden** with their network MAC address.
3. In Thonny's serial Shell press **Ctrl+C** to stop the server. Type:

   ```python
   register_mac("AA:BB:CC:DD:EE:FF")  # replace with TA's displayed MAC
   serve()
   ```

4. Reload the page on the TA phone: it should now be allowed. The MAC is saved in `allowed_macs.txt` on the board, so restarting does not un-register the phone.

**If Thonny has reset the Python session**, re-open the file and instead add the TA's MAC to `ALLOWED_MACS`, save and reboot. The saved-file method above is faster when the REPL retains the globals after Ctrl+C.

## Understand the code (oral evaluation)

All key functions are in `main.py`:

| Function | What it does | Networking concept |
|---|---|---|
| `start()` | Starts the WPA2 Wi-Fi hotspot and hardware | Wi-Fi, AP mode, IP and DHCP |
| `connected_clients()` | Gets MAC and IP for each associated station | Link layer (MAC) + network layer (IP) |
| `find_mac(ip)` | Finds a request's MAC from ESP32's station list | Access control |
| `check_touch()` | Counts presses on GPIO 4 every 100ms | Hardware/app state |
| `parse_request()` | Reads the HTTP method/path/body and waits for missing bytes | TCP byte stream and HTTP |
| `handle_request()` | Checks allow-list and handles API paths | HTTP + JSON |
| `make_response()` | Adds the status line and `Content-Length` | HTTP response format |
| `serve()` | Accepts client sockets, checks for ready connections, sends responses | Transport layer: TCP sockets |
| `register_mac()` | Saves a new allowed MAC locally from USB | Administration/access control |

**Why `select.poll()`?** It is the one networking feature that is somewhat advanced but necessary here. It lets one simple `while True` loop check several TCP sockets without getting stuck waiting on a client that disconnects halfway through a request. There are **no custom server classes, threads, or external HTTP frameworks**.

### The API (tested by TA using `curl`)

| Request | Successful reply |
|---|---|
| `GET /api/status` | `200` with `{"led":"off","touches":0}` (actual count changes) |
| `POST /api/led` + `{"state":"on"}` | `200` with `{"led":"on"}` |
| `POST /api/led` + `{"state":"off"}` | `200` with `{"led":"off"}` |
| `GET /api/clients` | `200` with a JSON list of `{mac,ip,allowed}` records |
| Invalid JSON or invalid state | `400 Bad Request` |
| Unknown path or HTTP method | `404 Not Found` |
| Unregistered MAC / unknown IP-MAC mapping | `403 Forbidden`, including MAC on HTML 403 page |

**Important:** If you test with an unregistered laptop, **every request returns 403**, even a bad JSON request. Register the laptop first to test the 200, 400, and 404 responses.

### Test commands on a registered laptop

```bash
curl -i http://192.168.4.1/api/status
curl -i http://192.168.4.1/api/clients
curl -i -X POST -H "Content-Type: application/json" -d '{"state":"on"}' http://192.168.4.1/api/led
curl -i -X POST -H "Content-Type: application/json" -d '{"state":"off"}' http://192.168.4.1/api/led
curl -i -X POST -H "Content-Type: application/json" -d 'hello' http://192.168.4.1/api/led
curl -i http://192.168.4.1/nothing-here
```

In Windows PowerShell, use `curl.exe` instead of `curl` if `curl` is an alias. For an incomplete client test, type `nc 192.168.4.1 80`, then type `GET /` without finishing the request and press Ctrl+C. The other phone should still work.

## Performance evaluation (real measurements required)

### Metric 1: HTTP latency

1. Open the dashboard on a registered phone **1m** from the ESP32.
2. Press **Measure 10 requests**. Copy down the displayed ten values and average.
3. Move the same phone to the far end of the room and repeat.
4. Compare the averages in **milliseconds** and discuss Wi-Fi signal/distance.

### Metric 2: Touch-to-screen delay

1. Film the GPIO 4 wire **and** the phone's displayed counter together.
2. Touch the wire ten separate times, allowing release between touches.
3. Use the video timestamps to calculate the delay from finger contact to the number increasing.
4. Average the ten values and compare with the **100ms touch sampling** and **500ms webpage polling** intervals. The display is required to update in under 2s.

Record your real results below after you test the ESP32. **Do not invent results**: measurements depend on the actual board, phones and room conditions.

| Metric | Measurements | Average |
|---|---|---|
| GET `/api/status` latency at 1 m | [10 measurements to add] | [TBD] ms |
| GET `/api/status` latency across room | [10 measurements to add] | [TBD] ms |
| Touch-to-screen delay | [10 measurements to add] | [TBD] ms |

**Comparison and discussion:** [Complete after measuring on the real hardware.]

## Why MAC filtering is limited (at least three limitations for README grade)

1. **MAC spoofing**: a person may clone an authorized device's MAC address; it is not cryptographic authentication.
2. **Private/randomized MACs**: modern phones may present a different MAC than the hardware address, invalidating a stored entry.
3. **MAC exposure**: a MAC address is broadcast in local Wi-Fi operation and is not a secret credential.
4. **Shared WPA2 password**: someone who knows the Wi-Fi password can join the network even if the HTTP server later denies them. It is an application-level restriction, not a radio-level block.

## Troubleshooting

- **No Wi-Fi SSID:** check cable, firmware, Shell error messages; board reset.
- **Thonny says waiting for device:** check the serial COM port, USB data cable, or another program holding the port.
- **403 on your phone:** enter the MAC actually used on the `CN-TeamNN` Wi-Fi network; check network's privacy setting; save/reboot or register from USB.
- **403 on laptop curl:** add laptop MAC to the list too; TA needs curl access.
- **Touch count is always zero:** attach jumper to GPIO 4; touch free wire end; watch baseline; original ESP32 touch-capable pin required.
- **Touch count too sensitive / false triggering:** keep jumper away from noisy electronics and re-calibrate with no hand near it; adjust thresholds after testing if needed.
- **LED behaves backward or doesn't light:** your board may have an active-low LED, an RGB-only LED, or no LED on GPIO 2. Check your exact board pinout and adjust code if necessary.
- **No MAC-to-IP match:** check MicroPython version with `import os; print(os.uname())`. Older firmware may report RSSI instead of IP and thus deny all; use 1.29.0+ as your course requests.
- **Two devices cannot access simultaneously:** confirm AP allows at least three clients and all devices connected to correct SSID. This implementation uses a nonblocking socket poll loop.

## Repository and grading

Push all three files in this ZIP to **your team's GitHub repository**. Have all three members make meaningful changes and commits; the PDF says zero or unusually low contributions and weak oral defense can cause a zero. Book your TA appointment as required by the course. The initial Dec 3 team-form deadline in the handout has already passed; ask the teaching staff about late registration if that applies to your team.

Suggested **three-person roles**, with shared reviewing and demo practice:

- **Member 1 (Wi-Fi/TCP):** `start()`, `connected_clients()`, `find_mac()`, `serve()`; show WPA2, DHCP, TCP, disconnected-client handling.
- **Member 2 (HTTP/UI):** `parse_request()`, `handle_request()`, `make_response()`, `index.html`; show curl, status codes, two-phone refresh.
- **Member 3 (hardware/assessment):** `check_touch()`, LED GPIO 2, `register_mac()`, latency/touch-delay experiment, evaluation and README limitations.

Each team member should understand the whole solution before the oral examination. You may modify these roles as long as contribution is real and the GitHub history supports it.

## Authoritative references

- Course project PDF supplied by the instructor (Nov 26, 2026).
- [MicroPython v1.29.0 WLAN documentation](https://docs.micropython.org/en/v1.29.0/library/network.WLAN.html).
- [MicroPython socket documentation](https://docs.micropython.org/en/v1.29.0/library/socket.html).
- [MicroPython select documentation](https://docs.micropython.org/en/v1.29.0/library/select.html).
