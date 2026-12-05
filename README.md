# Blender Deck

**English** | [한국어](README.ko.md)

Blender Deck is a 16-button USB touchscreen for navigating Blender on a Mac. Keep one hand on the mouse and use the other to flip between views, orbit a model, change shading, play the timeline or render a frame. The first three columns follow the familiar numpad layout. All four rows fit within reach of one index finger on the 4-inch display.

<a href="docs/images/blender-deck.jpg"><img src="docs/images/blender-deck.jpg" width="500" alt="Blender Deck connected over USB, showing all 16 touch controls"></a>

The photo shows the board in use. In the standalone edition, the upper-right corner shows USB status. Tap the Blender logo at the upper left to return to the title screen.

**[▶ Watch the 38-second demo on YouTube](https://youtu.be/ZAAMcYwI5RE)**

[![Play the Blender Deck demo on YouTube](https://i.ytimg.com/vi/ZAAMcYwI5RE/maxresdefault.jpg)](https://youtu.be/ZAAMcYwI5RE)

Watch the buttons alongside Suzanne in a live Blender viewport as she turns from front to back, orbits and enters camera view. Original music: *Four Corners*.

<details>
<summary>View the standalone title screen and button layout</summary>

![Blender Deck ver1.0 title screen](blender-home.png)

![Standalone Blender Deck button layout](패드%20배치.png)

</details>

## Using the deck

Connect the programmed board with a USB **data** cable and open Blender. When the dot beside **USB** turns light blue, bring Blender to the front and place the pointer over the 3D Viewport you want to control. Each tap briefly outlines the button and sends one action. Blender’s **Emulate Numpad** setting can stay off.

### Button guide

The buttons are listed from left to right, one row at a time. Shortcuts below refer to Blender’s default keymap.

| Row | Button | In Blender |
| --- | --- | --- |
| 1 | **Top** | Top view on the first tap, Bottom on the next. Tap again to return to Top. |
| 1 | **Orbit Up** | Orbit upward one step around the current pivot, like Numpad 8. |
| 1 | **Viewport** | Cycle Wireframe → Solid → Material Preview → Rendered → Wireframe. |
| 1 | **Play Ani** | Start timeline playback. Tap again to pause on the frame you reached. |
| 2 | **Orbit Left** | Orbit left one step, like Numpad 4. |
| 2 | **Projection** | Switch between perspective and orthographic projection, like Numpad 5. |
| 2 | **Orbit Right** | Orbit right one step, like Numpad 6. |
| 2 | **Side Bar** | Open or close the right sidebar of the 3D Viewport using Blender’s `N` shortcut. |
| 3 | **Front** | Alternate between Front and Back views. |
| 3 | **Orbit Down** | Orbit downward one step, like Numpad 2. |
| 3 | **Right** | Alternate between Right and Left views. |
| 3 | **Frame All** | Fit all visible objects in the viewport, like Home. |
| 4 | **Camera** | Enter or leave the active camera’s view, like Numpad 0. |
| 4 | **Local View** | Isolate the selected objects in this viewport. Tap again to restore the surrounding scene. |
| 4 | **Focus** | Frame the selection, like Numpad Decimal. Useful for orbiting a small part of a larger model. |
| 4 | **Render** | Start a still render of the current frame using the active camera and the scene’s render settings. |

**Opposite views.** Tap the same axis button twice in the same viewport. Both directions follow Blender’s Smooth View preference. Orbit, Camera, Frame All and Focus use Blender’s native movement. Projection and Local View blend the previous viewport into the new one for the same configured interval. After a different deck button, the next axis tap starts with the direction printed on the pad. For a direct jump, hold Control on the Mac while tapping **Top**, **Front** or **Right** to get Bottom, Back or Left.

**Shading.** The **Viewport** button reads the current mode from the viewport under the pointer. If you switch to Material Preview in Blender’s header, the next tap selects Rendered. The **Render** button starts a separate still render.

## Hardware and software

| Component | Tested configuration |
| --- | --- |
| Touchscreen | GUITION ESP32-4848S040C_I, ESP32-S3 with 16 MB flash and OPI PSRAM |
| Display and touch | 480 × 480 ST7701S RGB panel, GT911 capacitive touch |
| USB | Onboard CH340 USB-to-serial bridge at 115200 baud |
| Mac | Blender 5.3 on macOS, Xcode Command Line Tools for `clang` |
| Firmware tools | Arduino CLI, Espressif ESP32 core 3.3.3, GFX Library for Arduino 1.6.5 |

### Find the board on AliExpress

Start with `GUITION ESP32-4848S040C_I`. If the listing omits the suffix, try `ESP32-4848S040 4 inch 480x480 capacitive touch`. Select the **4-inch capacitive-touch** version and check the model number, ST7701S display, GT911 touch controller and 16 MB flash against the table above. The firmware uses this board’s pin layout.

[Original AliExpress listing](https://www.aliexpress.com/item/1005008214679682.html) | [Search AliExpress by board number](https://www.aliexpress.com/w/wholesale-esp32-4848s040.html) | [GUITION specifications](https://www.guition.com/esp32-display-module/esphome-screen)

The ESP32 sends button events over USB. A Blender startup module reads them and a small Cocoa library delivers key events to the active Blender window. The board reconnects when you unplug it and plug it back in. The display runs from a static framebuffer at an 8 MHz pixel clock, with the artwork and touch coordinates rotated together by 90° clockwise.

## Install

Download or clone this repository and run the commands from its root in a macOS terminal. If your board already shows Blender Deck, go straight to **Install the Blender module**.

### 1. Build and flash the board

**Prebuilt firmware.** Download `BlenderDeck-v1.0.0-firmware.bin` from the [v1.0.0 release](https://github.com/jvisualschool/BlenderDeck/releases/tag/v1.0.0). This is a complete flash image for the board above. Quit Blender and close any serial monitor first. Writing this image replaces the contents of the board’s flash. Back up anything you want to keep. With esptool 5 installed, identify the board’s port by unplugging and reconnecting it, then run the following from the download folder. After flashing, continue to step 2.

```sh
ls /dev/cu.*
DECK_PORT="/dev/cu.wchusbserialXXXXX"
esptool --chip esp32s3 --port "$DECK_PORT" write-flash 0x0 BlenderDeck-v1.0.0-firmware.bin
```

**Build from source.** Use a USB data cable and install Arduino CLI. Quit Blender and close any serial monitor to release the port. Uploading replaces the board’s existing firmware, so back it up first if you want to restore it later. The firmware uses the pinout of the exact board listed above.

```sh
DECK_INDEX="https://espressif.github.io/arduino-esp32/package_esp32_index.json"
arduino-cli core update-index --additional-urls "$DECK_INDEX"
arduino-cli core install esp32:esp32@3.3.3 --additional-urls "$DECK_INDEX"
arduino-cli lib install "GFX Library for Arduino@1.6.5"

DECK_BOARD="esp32:esp32:esp32s3:FlashSize=16M,PartitionScheme=huge_app,PSRAM=opi,USBMode=hwcdc,CDCOnBoot=default"
arduino-cli compile --fqbn "$DECK_BOARD" --build-path "$PWD/build" Viewpad
arduino-cli board list
```

From `board list`, find the board’s **Port** entry. Replace the example port below with that value, then upload in the same terminal.

```sh
DECK_PORT="/dev/cu.wchusbserialXXXXX"
arduino-cli upload --port "$DECK_PORT" --fqbn "$DECK_BOARD" --input-dir "$PWD/build" Viewpad
```

The pad starts on the Blender logo. Tap anywhere to open the four rows of buttons. The USB dot stays gray until the Blender module connects. [Espressif board package](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) | [Arduino GFX](https://github.com/moononournation/Arduino_GFX)

### 2. Install the Blender module

Build the native helper on your Mac. The commands below install the three required files in Blender 5.3’s user startup folder.

```sh
clang -fobjc-arc -Os -Wall -Wextra -framework Cocoa -dynamiclib native_keys.m -o blender_viewpad_usb/native_keys.dylib

DECK_STARTUP="$HOME/Library/Application Support/Blender/5.3/scripts/startup/blender_viewpad_usb"
mkdir -p "$DECK_STARTUP"
install -m 644 blender_viewpad_usb/__init__.py blender_viewpad_usb/view_transition.py blender_viewpad_usb/native_keys.dylib "$DECK_STARTUP/"
```

Launch Blender and wait for the blue USB dot. For a quick check, hover over the 3D Viewport and tap **Front** twice. You should see Front and then Back. Tap **Side Bar** twice to open and close the sidebar.

### Troubleshooting

| Symptom | What to check |
| --- | --- |
| The board is powered but no port appears | Try a known USB data cable. Unplug and reconnect the board while comparing the output of `arduino-cli board list`. |
| A port appears but the USB dot stays gray | Close other Blender instances and serial monitors. The module tries its configured port, then accepts a single `/dev/cu.wchusbserial*` device. For a differently named port or several adapters, set `KNOWN_PORT` in `blender_viewpad_usb/__init__.py` to the correct path, reinstall the module and restart Blender. |
| The dot is blue but a view button does something unexpected | Activate the Blender window and put the pointer over the intended 3D Viewport. Native shortcuts follow the editor under the pointer and your Blender keymap. |
| The module fails to load | Check that `__init__.py`, `view_transition.py` and `native_keys.dylib` are together in the startup folder for the Blender version you launched. The library’s architecture must match Blender’s. |

## Project files

| File | Purpose |
| --- | --- |
| [Viewpad/Viewpad.ino](Viewpad/Viewpad.ino) | Display and touch setup, button feedback and USB protocol. |
| [Viewpad/artwork.h](Viewpad/artwork.h) | Compiled screen artwork and the 16 touch rectangles. Included for firmware builds. |
| [blender_viewpad_usb/__init__.py](blender_viewpad_usb/__init__.py) | Port discovery, reconnect logic and Blender actions. |
| [native_keys.m](native_keys.m) | Native Cocoa key-event helper for macOS. |
| [tools/artwork.py](tools/artwork.py) | Generates the UI image and the firmware header. After editing labels, icons or positions, run it on macOS with Python and Pillow, then rebuild and flash. |
| [tools/check_input.py](tools/check_input.py) | Exercises all 16 controls in a disposable Blender window using a virtual serial port, including playback, sidebar state, shading and completion of a still render. |

The orange symbol in the header is from the Blender project. [Original app icon](https://github.com/blender/blender/blob/main/release/freedesktop/icons/scalable/apps/blender.svg)
