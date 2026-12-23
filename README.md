# ESP32 Wi-Fi Controller

**Course:** CSEN B403 – Introduction to Communication Networks  
**Team Number:** 33  
**Team Members:** Maya Shereef (22002155), Layan Mohamed (22002241), Mohamed Hany (22002109)

## Project Idea

In this project, we created a small Wi-Fi network using an ESP32. We can connect our phones to the network and open a webpage to turn an LED on and off. We can also see how many times the touch wire has been touched and which devices are connected.

The ESP32 works as both the Wi-Fi access point and the server, so we don't need an internet connection.

## How It Works

The ESP32 creates a Wi-Fi network called CN-TeamNN, where NN is our team number. We used WPA2 with a password to protect the network. DHCP automatically gives each connected device an IP address. The ESP32 uses the IP address 192.168.4.1.

We used Python sockets to create a TCP server on port 80. The server receives requests from the connected phones and laptop. We also used select.poll() so the server can handle more than one device and continue working if a device disconnects.

We created the webpage using HTML, CSS and JavaScript. It sends HTTP requests to the ESP32 and receives JSON responses. The ON and OFF buttons control the LED connected to GPIO 2.

We also connected a wire to GPIO 4 to count touches. The ESP32 checks the wire every 100 ms, while the webpage checks for updates every 500 ms.

We added a list of allowed MAC addresses to control which devices can access the webpage. When a device opens the page, the ESP32 finds its MAC address using its IP address and checks if it is in the allowed list. If the device is not registered, the server sends a 403 Forbidden response.

## Project Files

The main file is main.py, which contains the Wi-Fi setup, server, LED control, touch counter and MAC address checking.

The index.html file contains the webpage, including the buttons, touch counter and connected devices. The README.md file contains information about the project and how to run it.

## How to Run the Project

First, connect the ESP32 to the laptop using a USB data cable. Open Thonny and select the MicroPython (ESP32) interpreter and the correct port. Make sure to use MicroPython 1.29.0 or newer.

In main.py, change TEAM_NUMBER, WIFI_PASSWORD and ALLOWED_MACS to our team's values. Then upload main.py and index.html to the ESP32 using Thonny.

After uploading the files, restart the ESP32 and connect the phones and laptop to its Wi-Fi network. On an allowed device, open a browser and enter http://192.168.4.1. Finally, test the ON and OFF buttons, touch the wire and check if the counter changes.

## HTTP Requests

We used three main HTTP requests in our project. GET /api/status shows the current LED state and the number of touches. POST /api/led is used to turn the LED on or off by sending a JSON value. GET /api/clients shows the connected devices with their MAC addresses, IP addresses and whether they are allowed.

The server sends 200 OK when a request works successfully. It sends 400 Bad Request when the JSON data or LED state is invalid. If a device is not allowed, it sends 403 Forbidden. For an unknown path or method, it sends 404 Not Found.

During the demo, we can register the TA's phone by first connecting it to our Wi-Fi network. We then check the MAC address shown on the 403 page and use the register_mac() function in Thonny to add it to the allowed list. After that, we restart the server.

## Limitations of MAC Address Checking

MAC address checking is useful for controlling which devices can access our webpage, but it has some limitations. Another device can copy or change a MAC address. Also, some phones use private Wi-Fi addresses, so their MAC addresses might change. Another limitation is that knowing the Wi-Fi password still allows someone to connect to the network, even if the server blocks them from using the webpage.

## Performance Testing

For each test, we took 10 measurements and calculated the average.

The average response time for GET /api/status at 1 metre was 55.70 ms. At the far end of the room, the average response time was 54.60 ms. The average time from touching the wire until the number changed on the phone was 350 ms.

### Results and Observations

We measured the response time of GET /api/status at two different distances. At 1 metre, the average was 55.70 ms, while at the far end of the room, it was 54.60 ms.

The difference between the two results was only 1.10 ms, which means that the distance did not make a noticeable difference in our test.

For the touch counter, the average delay was around 350 ms from touching the wire until the number changed on the phone. Our program checks the touch pin every 100 ms, while the webpage checks for updates every 500 ms. This makes the measured delay reasonable compared to the two checking intervals.
