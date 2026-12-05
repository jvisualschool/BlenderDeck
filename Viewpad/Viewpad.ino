#include <Arduino_GFX_Library.h>
#include <Wire.h>
#include <algorithm>
#include "artwork.h"

// GUITION ESP32-4848S040C_I, ST7701S RGB, GT911, CH340 USB-UART.
// A static PSRAM framebuffer can feed LCD DMA directly at this clock.
constexpr uint32_t panelClockHz = 8000000;
Arduino_SWSPI panelCommands(-1, 39, 48, 47, -1);
Arduino_ESP32RGBPanel rgb(18, 17, 16, 21,
    11, 12, 13, 14, 0, 8, 20, 3, 46, 9, 10, 4, 5, 6, 7, 15,
    1, 10, 8, 20, 1, 10, 8, 10, 0, panelClockHz, false, 0, 0, 0);
Arduino_RGB_Display screen(480, 480, &rgb, 1, false, &panelCommands, -1,
    st7701_type9_init_operations, sizeof(st7701_type9_init_operations));

uint8_t touchAddress = 0;
char touchId[5] = {};
bool wasTouched = false, linked = false, onHome = true;
int highlighted = -1;
uint32_t highlightAt = 0, lastHost = 0, lastBeacon = 0;
char lineBuffer[48];
size_t lineLength = 0;
bool discardLine = false;

bool readRegister(uint8_t address, uint16_t reg, uint8_t *data, size_t length) {
    Wire.beginTransmission(address);
    Wire.write(reg >> 8);
    Wire.write(reg & 255);
    if (Wire.endTransmission(false) != 0 || Wire.requestFrom(address, length) != length) return false;
    for (size_t i = 0; i < length; ++i) data[i] = Wire.read();
    return true;
}

void acknowledgeTouch() {
    Wire.beginTransmission(touchAddress);
    Wire.write(0x81);
    Wire.write(0x4e);
    Wire.write(0);
    Wire.endTransmission();
}

void drawBackground() {
    uint16_t *pixel = screen.getFramebuffer();
    const uint16_t *runs=onHome ? homeArtwork : artwork;
    size_t count=onHome ? sizeof(homeArtwork)/sizeof(*runs) : sizeof(artwork)/sizeof(*runs);
    for (size_t i=0;i<count;i+=2) pixel=std::fill_n(pixel,runs[i],runs[i+1]);
    if (!onHome && linked) screen.fillCircle(usbDotX,23,3,0x5eff);
    screen.flush();
}

void drawKeyOutline(int index, uint16_t color) {
    const Key &key = keys[index];
    // The inset is entirely inside the key's solid fill, including its corners.
    for (int inset = 3; inset <= 4; ++inset)
        screen.drawRoundRect(key.x+inset, key.y+inset, key.w-2*inset, key.h-2*inset, 9-inset, color);
}

void highlightKey(int next) {
    if (highlighted == next) return;
    if (highlighted >= 0) drawKeyOutline(highlighted, keys[highlighted].fill);
    highlighted = next;
    if (next >= 0) drawKeyOutline(next, 0xafff);
    screen.flush();
}

void setLinked(bool active) {
    if (linked == active) return;
    linked = active;
    if (onHome) return;
    screen.fillCircle(usbDotX, 23, 3, active ? 0x5eff : 0x5b2e);
    screen.flush();
}

int keyAt(int x, int y) {
    for (size_t i = 0; i < sizeof(keys)/sizeof(keys[0]); ++i) {
        const Key &key = keys[i];
        if (x >= key.x && x < key.x+key.w && y >= key.y && y < key.y+key.h) return i;
    }
    return -1;
}

void pollTouch() {
    uint8_t status;
    if (!touchAddress || !readRegister(touchAddress, 0x814e, &status, 1) || !(status & 0x80)) return;
    uint8_t point[4];
    int count = status & 15;
    bool first = count == 1 && !wasTouched;
    bool valid = first && readRegister(touchAddress, 0x8150, point, sizeof(point));
    acknowledgeTouch();
    wasTouched = count != 0;
    if (!valid) return;
    int rawX = point[0] | (point[1] << 8);
    int rawY = point[2] | (point[3] << 8);
    // Invert the clockwise rotation from logical UI to physical panel.
    int x=rawY, y=479-rawX;
    if (onHome || (x>=0 && x<200 && y>=0 && y<47)) {
        onHome=!onHome;
        highlighted=-1;
        drawBackground();
        return;
    }
    int key = keyAt(x,y);
    if (key < 0) return;
    highlightAt = millis();
    highlightKey(key);
    Serial.printf("VPAD1 KEY %s\n", keys[key].name);
}

void reportStatus() {
    Serial.printf("VPAD1 READY 480x480 touch=%s address=0x%02x linked=%u rotation=CW90 headerOffsetX=%d gridLeft=%d scan=direct pclk=%lu page=%s\n",
        touchAddress ? touchId : "missing", touchAddress, unsigned(linked), headerOffsetX, keys[0].x, static_cast<unsigned long>(panelClockHz),onHome?"HOME":"BLENDER");
}

void pollHost() {
    while (Serial.available()) {
        char ch = Serial.read();
        if (ch == '\r') continue;
        if (ch == '\n') {
            lineBuffer[lineLength] = 0;
            if (!discardLine && strcmp(lineBuffer, "VPAD1 HOST") == 0) {
                lastHost = millis();
                setLinked(true);
            } else if (!discardLine && strcmp(lineBuffer, "VPAD1 STATUS") == 0) {
                reportStatus();
            }
            lineLength = 0;
            discardLine = false;
        } else if (lineLength < sizeof(lineBuffer) - 1) {
            lineBuffer[lineLength++] = ch;
        } else {
            discardLine = true;
        }
    }
}

void setup() {
    Serial.begin(115200);
    if (!screen.begin() || !screen.getFramebuffer()) {
        for (;;) { Serial.println("VPAD1 ERROR DISPLAY"); delay(1000); }
    }
    drawBackground();
    pinMode(38,OUTPUT); digitalWrite(38,HIGH);
    Wire.begin(19, 45, 400000);
    Wire.setTimeOut(20);
    for (uint8_t address : {uint8_t(0x5d), uint8_t(0x14)}) {
        if (readRegister(address, 0x8140, reinterpret_cast<uint8_t *>(touchId), 4) && touchId[0] == '9') {
            touchAddress = address;
            acknowledgeTouch();
            break;
        }
    }
    reportStatus();
}

void loop() {
    pollHost();
    pollTouch();
    uint32_t now = millis();
    if (highlighted >= 0 && !wasTouched && now-highlightAt >= 120) {
        highlightKey(-1);
    }
    if (linked && now-lastHost > 4500) setLinked(false);
    if (now-lastBeacon >= 1000) { lastBeacon = now; reportStatus(); }
    delay(8);
}
