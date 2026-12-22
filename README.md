# ESP32 Wi-Fi Controller

Course: CSEN B403 - Introduction to Communication Networks  
Team number: [33]  
Team members: [Maya Shereef 22002155
Layan Mohamed 22002241
Mohamed Hany 22002109]

## Project idea

For this project, we made a small Wi-Fi network using an ESP32. We can connect our phones to it and open a webpage to turn the LED on and off. We can also see how many times the touch wire has been touched and which devices are connected.

The ESP32 works as both the Wi-Fi access point and the server, so we don't need an internet connection.

## How it works

The ESP32 creates a Wi-Fi network called CN-TeamNN, where NN is our team number. We used WPA2 with a password to protect the network. DHCP gives each connected device an IP address. The ESP32's address is 192.168.4.1.

We used Python sockets to make a TCP server on port 80. The server receives requests from the phones and laptop. We used select.poll() so it can deal with more than one device and continue working if a device disconnects.

The webpage is made using HTML, CSS and JavaScript. It sends HTTP requests to the ESP32 and receives JSON responses. The ON and OFF buttons control the LED on GPIO 2. A wire connected to GPIO 4 is used to count touches. The ESP32 checks the wire about every 100 ms, and the webpage checks for updates about every 500 ms.

We also added a list of allowed MAC addresses. When a device opens the page, the ESP32 looks up its MAC address using the connected device's IP address. If it is not on the list, the server sends a 403 Forbidden response.

## Files

- main.py: Wi-Fi setup, server, LED, touch counter and MAC address checking.
- index.html: The webpage that shows the buttons, touch count and connected devices.
- README.md: Information about the project and how to run it.

## How to run the project

1. Connect the ESP32 to the laptop with a USB data cable.
2. Open Thonny and select the MicroPython (ESP32) interpreter and the correct port. Use MicroPython 1.29.0 or newer.
3. In main.py, change TEAM_NUMBER, WIFI_PASSWORD and ALLOWED_MACS to our team's values.
4. Upload main.py and index.html to the ESP32 using Thonny.
5. Restart the board and connect the phones and laptop to its Wi-Fi network.
6. On an allowed device, open http://192.168.4.1 in a browser.
7. Test both LED buttons, touch the wire and check that the counter changes.

## HTTP requests

- GET /api/status: Shows the LED state and the number of touches.
- POST /api/led: Turns the LED on or off using a JSON state value.
- GET /api/clients: Shows connected devices with their MAC addresses, IP addresses and whether they are allowed.

The server sends 200 if a request works, 400 for invalid JSON or an invalid LED state, 403 if a device is not allowed, and 404 for an unknown path or method.

During the demo, we can register the TA's phone by connecting it to the Wi-Fi, checking the MAC address on the 403 page, and using the register_mac() function in Thonny. Then we can restart the server.

## Limitations of MAC address checking

MAC addresses are useful for this project, but they are not a perfect way to secure a network:

1. A MAC address can be copied or changed by another device.
2. Some phones use private Wi-Fi addresses, so their MAC address might change.
3. Knowing the Wi-Fi password still lets someone join the Wi-Fi network, even if the server blocks them from using the webpage.

## Performance testing

We need to take 10 measurements for each test and calculate the average.

- Average time for GET /api/status at 1 metre: [ 55.70  ] ms
- Average time for GET /api/status at the far end of the room: [ 54.60  ] ms
- Average time from touching the wire until the number changes on a phone: [ 350  ] ms

For the first two tests, we compare the response time at the two distances. For the touch test, we record the wire and the phone screen together and measure the delay from the video. We compare it with the 100 ms touch checking interval and the 500 ms webpage update interval.

What we noticed from our results:We measured the response time of GET /api/status 10 times at each distance. The average was 55.70 ms at 1 metre and 54.60 ms at the far end of the room. The difference was only 1.10 ms, so the distance did not have a noticeable effect on the response time during our test.

The average response time was 55.70 ms at 1 metre and 54.60 ms at the far end of the room. The difference was only 1.10 ms, so distance did not make much difference in our test.

For the touch counter, we estimate a delay of around 350 ms. Our program checks the touch pin every 100 ms, and the webpage checks for updates every 500 ms, so this estimated delay is reasonable.

