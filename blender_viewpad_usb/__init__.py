"""Blender startup module for the GUITION 4x4 viewport pad (macOS)."""
from collections import deque
import ctypes
import errno
import fcntl
import glob
import os
from pathlib import Path
import sys
import termios
import time
import tty

import bpy

from .view_transition import blend_view, clear_transitions

# macOS hardware key codes for the extended keypad. Home is the navigation key.
KEYS = {
    "SIDEBAR": (45, "n"), "PLAY": (90, "\uf717"), "RENDER": (80, "\uf716"),
    "0": (82, "0"), "1": (83, "1"), "2": (84, "2"), "3": (85, "3"),
    "4": (86, "4"), "5": (87, "5"), "6": (88, "6"), "7": (89, "7"),
    "8": (91, "8"), "9": (92, "9"), "PLUS": (69, "+"), "MINUS": (78, "-"),
    "DIVIDE": (75, "/"), "DECIMAL": (65, "."), "ENTER": (76, "\x03"), "HOME": (115, "\uf729"),
}
# F18 routes this pad action to the editor under the pointer.
KEYS["SHADING"] = (79, "\uf715")
PAD_EVENTS = {"7": "NUMPAD_7", "1": "NUMPAD_1", "3": "NUMPAD_3", "5": "NUMPAD_5", "DIVIDE": "NUMPAD_SLASH", "SHADING": "F18"}
SCREEN_EVENTS = {"RENDER": "F19", "PLAY": "F20"}
SHADING_MODES = ("WIREFRAME", "SOLID", "MATERIAL", "RENDERED")
KNOWN_PORT = "/dev/cu.wchusbserial20210"
PREFIX = b"VPAD1 READY 480x480 touch=9"
bridge = None
OPPOSITE = {"NUMPAD_7": "BOTTOM", "NUMPAD_1": "BACK", "NUMPAD_3": "LEFT"}
pad_keymap_items = []
pending_pad_events = deque(maxlen=64)


class VIEW3D_OT_viewpad_action(bpy.types.Operator):
    """Handle a pad action in the viewport that received its input event."""
    bl_idname = "view3d.viewpad_action"
    bl_label = "Viewpad Action"
    bl_options = {"INTERNAL"}

    def invoke(self, context, event):
        now = time.monotonic()
        while pending_pad_events and pending_pad_events[0][0] < now:
            pending_pad_events.popleft()
        pending = next((entry for entry in pending_pad_events if entry[1] == event.type), None)
        if pending is None:
            return {"PASS_THROUGH"}
        pending_pad_events.remove(pending)
        _, _, source, sequence = pending
        if event.type == SCREEN_EVENTS["PLAY"]:
            source.last_axis = None
            if context.screen.is_animation_playing:
                bpy.ops.screen.animation_cancel(restore_frame=False)
            else:
                bpy.ops.screen.animation_play()
            return {"FINISHED"}
        if event.type == SCREEN_EVENTS["RENDER"]:
            source.last_axis = None
            if not bpy.app.is_job_running("RENDER") and bpy.ops.render.render.poll():
                bpy.ops.render.render("INVOKE_DEFAULT", animation=False, use_viewport=True)
            return {"FINISHED"}
        if event.type == PAD_EVENTS["SHADING"]:
            source.last_axis = None
            shading = context.space_data.shading
            shading.type = SHADING_MODES[(SHADING_MODES.index(shading.type) + 1) % len(SHADING_MODES)]
            return {"FINISHED"}
        if event.ctrl or event.shift or event.alt or event.oskey:
            source.last_axis = None
            return {"PASS_THROUGH"}
        if event.type in {"NUMPAD_5", "NUMPAD_SLASH"}:
            source.last_axis = None
            operator = bpy.ops.view3d.view_persportho if event.type == "NUMPAD_5" else bpy.ops.view3d.localview
            if operator.poll():
                return blend_view(context, operator)
            return {"PASS_THROUGH"}
        target = (context.window.as_pointer(), context.region.as_pointer(), event.type)
        reverse = source.last_axis == (sequence-1, target)
        source.last_axis = None if reverse else (sequence, target)
        if reverse and bpy.ops.view3d.view_axis.poll():
            return bpy.ops.view3d.view_axis("INVOKE_DEFAULT", type=OPPOSITE[event.type])
        return {"PASS_THROUGH"}


def install_pad_keymap():
    bpy.utils.register_class(VIEW3D_OT_viewpad_action)
    keymaps = bpy.context.window_manager.keyconfigs.addon.keymaps
    for name, space_type, events in (("3D View", "VIEW_3D", PAD_EVENTS), ("Screen", "EMPTY", SCREEN_EVENTS)):
        keymap = keymaps.new(name=name, space_type=space_type)
        for event_type in events.values():
            item = keymap.keymap_items.new(VIEW3D_OT_viewpad_action.bl_idname, event_type, "PRESS", any=True, head=True)
            pad_keymap_items.append((keymap, item))


def remove_pad_keymap():
    clear_transitions()
    for keymap,item in pad_keymap_items:
        keymap.keymap_items.remove(item)
    pad_keymap_items.clear()
    pending_pad_events.clear()
    bpy.utils.unregister_class(VIEW3D_OT_viewpad_action)


def candidate_port():
    if os.path.exists(KNOWN_PORT):
        return KNOWN_PORT
    ports = glob.glob("/dev/cu.wchusbserial*")
    return ports[0] if len(ports) == 1 else None

class Viewpad:
    def __init__(self, find_port=candidate_port):
        self.find_port = find_port
        self.fd = None
        self.ready = False
        self.buffer = bytearray()
        self.last_beacon = 0
        self.sequence = 0
        self.last_axis = None
        self.native = ctypes.CDLL(str(Path(__file__).with_name("native_keys.dylib")))
        self.native.viewpad_tap.argtypes = [ctypes.c_ushort, ctypes.c_ushort]
        self.native.viewpad_tap.restype = ctypes.c_int

    def close(self):
        if self.fd is not None:
            os.close(self.fd)
        self.fd = None
        self.ready = False
        self.buffer.clear()
        self.last_axis = None
        pending_pad_events.clear()

    def open(self, port):
        self.fd = os.open(port, os.O_RDWR | os.O_NONBLOCK | os.O_NOCTTY)
        # Multiple Blender sessions must not consume each other's serial packets.
        fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        tty.setraw(self.fd, termios.TCSANOW)
        attrs = termios.tcgetattr(self.fd)
        attrs[2] |= termios.CLOCAL | termios.CREAD
        attrs[2] &= ~termios.HUPCL
        attrs[4] = attrs[5] = termios.B115200
        termios.tcsetattr(self.fd, termios.TCSANOW, attrs)
        termios.tcflush(self.fd, termios.TCIFLUSH)
        self.last_beacon = time.monotonic()

    def line_received(self, line):
        if line.startswith(PREFIX):
            self.ready = True
            self.last_beacon = time.monotonic()
            os.write(self.fd, b"VPAD1 HOST\n")
        elif self.ready and line.startswith(b"VPAD1 KEY "):
            token = line[10:].decode("ascii", "ignore")
            key = KEYS.get(token)
            if key:
                code, character = key
                self.sequence += 1
                event_type = PAD_EVENTS.get(token) or SCREEN_EVENTS.get(token)
                if self.native.viewpad_tap(code, ord(character)) and event_type:
                    # Cocoa posts asynchronously. The queue identifies pad events in Blender's keymap.
                    pending_pad_events.append((time.monotonic()+0.35, event_type, self, self.sequence))

    def tick(self):
        try:
            if self.fd is None:
                port = self.find_port()
                if not port:
                    return 1.0
                self.open(port)
            try:
                packet = os.read(self.fd, 4096)
                if not packet:
                    self.close()
                    return 1.0
                self.buffer.extend(packet)
            except BlockingIOError:
                pass
            while b"\n" in self.buffer:
                line, _, rest = self.buffer.partition(b"\n")
                self.buffer = bytearray(rest)
                self.line_received(bytes(line).rstrip(b"\r"))
            if len(self.buffer) > 1024:
                self.buffer.clear()
            if time.monotonic() - self.last_beacon > 5:
                self.close()
                return 2.0
            return 0.025
        except OSError as exc:
            self.close()
            if exc.errno not in (errno.EAGAIN, errno.EBUSY, errno.ENOENT, errno.ENXIO, errno.EIO):
                print("Viewpad USB:", exc)
            return 2.0

def poll():
    return bridge.tick()

def register():
    global bridge
    if bpy.app.background or sys.platform != "darwin" or bpy.app.timers.is_registered(poll):
        return
    bridge = Viewpad()
    install_pad_keymap()
    bpy.app.timers.register(poll, first_interval=1.0, persistent=True)

def unregister():
    global bridge
    if bpy.app.timers.is_registered(poll):
        bpy.app.timers.unregister(poll)
    if bridge:
        remove_pad_keymap()
        bridge.close()
        bridge = None
