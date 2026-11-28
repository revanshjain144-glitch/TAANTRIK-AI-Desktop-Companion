# TAANTRIK AI — Desktop Companion Robot

TAANTRIK is a desktop companion robot prototype with laptop-side Python modules and ESP8266 firmware.

## Repository contents

- `python/` — 14 Python source files for the desktop application, dashboard, gesture/camera handling, robot behavior, speech, utilities, and UDP communication.
- `firmware/esp8266/Taantrik_ESP8266.ino` — Arduino C++ firmware for the ESP8266 controller.
- `requirements.txt` — Python dependencies from the supplied project files.
- `docs/setup-notes.txt` — setup notes from the supplied project.

## Hardware / software split

The available firmware targets **ESP8266**, not ESP32. The laptop-side Python program communicates with the microcontroller over the network using the settings in `python/config.py`.

## Setup

1. Install Python and create a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Check `python/config.py` and set the correct camera index, ESP8266 IP address, and UDP ports for your own network.
4. Open `firmware/esp8266/Taantrik_ESP8266.ino` in Arduino IDE.
5. Select the correct ESP8266 board and port, then upload the sketch.
6. Run the Python entry point from the `python/` directory:

   ```bash
   python app.py
   ```

## Important notes

- Review `python/config.py` before running. Do not commit Wi-Fi passwords, private IP details, API keys, or other secrets.
- Confirm motor wiring and power supply before testing movement.
- The source files are preserved from the project files supplied in this conversation; this package has not been hardware-tested as a complete build.
- This repository contains the ESP8266 firmware that was available. It does not include a verified ESP32 C++ sketch.

## License

Add the license chosen by the project team before public distribution.
