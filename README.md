# ESP32 Wi-Fi Controller

**Course:** CSEN B403 – Introduction to Communication Networks  
**Team number:** [add team number]  
**Team members:** [add names]

## About the project

In this project, we use an ESP32 board to make a small Wi-Fi network. Our phones connect to the ESP32 and open a webpage where we can turn its LED on or off. The page also shows how many times the touch wire has been touched and which devices are connected.

The ESP32 works as both the Wi-Fi access point and the web server, so we don't need an internet connection.

## How it works

- **Wi-Fi and IP:** The ESP32 creates a password-protected Wi-Fi network called `CN-TeamNN`, where NN is our team number. It gives connected devices IP addresses using DHCP. The ESP32's address is `192.168.4.1`.
- **TCP:** We made a server using MicroPython's `socket` module on port 80. We use `select.poll()` so the server can handle requests from different devices without stopping when one device disconnects.
- **HTTP:** The ESP32 sends our `index.html` page to the phone. The buttons use HTTP requests to control the LED, and the page reads JSON data from the ESP32 to show the current values.
- **LED and touch:** We control the board's LED using GPIO 2. A wire on GPIO 4 is used as the touch input. The ESP32 checks the touch pin about every 100 ms and increases the counter once for each touch. The webpage checks for updates every 500 ms.
- **Access control:** We keep a list of allowed MAC addresses in the Python code. The ESP32 checks the MAC address linked to each client's IP address. If the device is not registered, it receives a `403 Forbidden` response instead of the dashboard or API data.

## Project files

- `main.py` — Wi-Fi setup, TCP server, LED, touch counter, HTTP requests and MAC checking.
- `index.html` — The webpage with ON/OFF buttons, touch count, connected devices and latency test.
- `README.md` — Setup steps and explanation of our design.

## How to run it

1. Connect the ESP32 to a laptop using a USB data cable.
2. Open **Thonny** and select **MicroPython (ESP32)** and the correct COM port. Install the MicroPython firmware required by the assignment (version 1.29.0 or newer) if needed.
3. Open `main.py` and edit `TEAM_NUMBER`, `WIFI_PASSWORD` and `ALLOWED_MACS`. Add the actual Wi-Fi MAC addresses of our phones and the laptop. The password must be at least 8 characters.
4. Save `main.py` and `index.html` **to the MicroPython device** using Thonny.
5. Restart the ESP32. Connect the phones and laptop to its `CN-TeamNN` Wi-Fi network.
6. On an allowed phone, open **http://192.168.4.1/** and try the LED buttons and touch wire.

If a phone uses a changing private Wi-Fi address, we need to use the MAC address shown for this particular Wi-Fi network.

## HTTP requests

| Request | What it does |
| --- | --- |
| `GET /api/status` | Returns the LED state and number of touches. |
| `POST /api/led` with `{"state":"on"}` or `{"state":"off"}` | Turns the LED on or off. |
| `GET /api/clients` | Lists connected devices, their MAC and IP addresses, and whether they are allowed. |

A successful request returns **200**. Invalid JSON or an invalid LED state returns **400**. An unregistered device gets **403**. An unknown page or method gets **404**.

To add the TA's phone during the demo, we can first let it join the Wi-Fi and read its MAC address from the 403 page. Then we stop the program in Thonny with Ctrl+C and run:

```python
register_mac("AA:BB:CC:DD:EE:FF")  # replace with the TA phone's MAC
serve()
```

This also saves the new MAC address on the board.

## Limitations of MAC checking

MAC addresses help us decide which devices can access the page, but this is not perfect security:

1. Someone can copy or **spoof** an allowed MAC address.
2. Phones sometimes use **private/random MAC addresses**, so their address may change.
3. A MAC address is **not a secret password**. Also, a person who knows the Wi-Fi password can join the network even if our server blocks access to the page.

## Performance measurements

We need to test the real ESP32 before filling in these results. We will take **10 measurements** for each case and calculate the average.

| Test | Average result |
| --- | --- |
| `GET /api/status` latency at 1 metre | [add result] ms |
| `GET /api/status` latency at the far end of the room | [add result] ms |
| Touch-to-screen delay (from video) | [add result] ms |

For the latency test, we can use the **Measure 10 requests** button on the webpage. For the touch delay, we will record the wire and the phone screen in the same video and measure how long it takes for the number to change. We will compare that delay with the 100 ms touch checking and 500 ms webpage updates.

**What we noticed during testing:** [write a short comparison after testing]

## Team work

- **Member 1:** [name and actual contribution]
- **Member 2:** [name and actual contribution]
- **Member 3:** [name and actual contribution]

All team members should understand the code and make their own contributions to the GitHub repository.

## Authoritative references

- Course project PDF supplied by the instructor (Nov 26, 2026).
- [MicroPython v1.29.0 WLAN documentation](https://docs.micropython.org/en/v1.29.0/library/network.WLAN.html).
- [MicroPython socket documentation](https://docs.micropython.org/en/v1.29.0/library/socket.html).
- [MicroPython select documentation](https://docs.micropython.org/en/v1.29.0/library/select.html).
