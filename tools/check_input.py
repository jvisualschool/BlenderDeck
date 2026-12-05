"""Exercise all 16 keys through a pseudo-terminal in a disposable Blender GUI."""
import json
import os
from pathlib import Path
import pty
import sys
import time
import traceback

import bpy

if "--factory-startup" not in sys.argv:
    raise RuntimeError("Use a separate Blender session with --factory-startup.")
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
import blender_viewpad_usb as pad

report = Path(sys.argv[sys.argv.index("--")+1])
master, slave = pty.openpty()
path = os.ttyname(slave)
device = pad.Viewpad(lambda: path)
events = []
contexts = []
records = []
axis_results = []
shading_results = []
rendered_frames = []

def record_render(scene, *args):
    rendered_frames.append(scene.frame_current)

expected = {
    **{str(i): f"NUMPAD_{i}" for i in range(10)}, "MINUS": "NUMPAD_MINUS",
    "SIDEBAR": "N", "PLAY": "F20", "RENDER": "F19", "SHADING": "F18", "PLUS": "NUMPAD_PLUS", "HOME": "HOME", "DIVIDE": "NUMPAD_SLASH",
    "DECIMAL": "NUMPAD_PERIOD", "ENTER": "NUMPAD_ENTER",
}
order = ["7","8","SHADING","PLAY","4","5","6","SIDEBAR","1","2","3","HOME","0","DIVIDE","DECIMAL","RENDER"]

class InputObserver(bpy.types.Operator):
    bl_idname = "wm.viewpad_input_check"
    bl_label = "Viewpad input check"

    def invoke(self, context, event):
        context.window_manager.modal_handler_add(self)
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if event.value == "PRESS" and event.type in expected.values():
            events.append(event.type)
            contexts.append([event.mouse_x,event.mouse_y,context.area.type if context.area else "",event.ctrl,event.shift,event.alt,event.oskey])
        return {"PASS_THROUGH"}

def finish(error=None):
    ok = not error and len(records) == 16 and all(row["event"] == expected[row["key"]] for row in records)
    report.write_text(json.dumps({"passed": bool(ok), "error": error, "records": records, "axis_pairs": axis_results, "shading_modes": shading_results, "rendered_frames": rendered_frames}, indent=2))
    device.close()
    os.close(master)
    os.close(slave)
    bpy.ops.wm.quit_blender()

def run_checks():
    window = bpy.context.window_manager.windows[0]
    area = next(a for a in window.screen.areas if a.type == "VIEW_3D")
    region = next(r for r in area.regions if r.type == "WINDOW")
    bpy.context.preferences.view.show_splash = False
    device.native.viewpad_tap(53, 27)
    yield 0.4
    if "--enable-event-simulate" in sys.argv:
        # Run the real Blender keymap in a separate window without taking focus
        # from the user's document. The Cocoa transport is covered in normal mode.
        key_types = {code: expected[name] for name,(code,_) in pad.KEYS.items()}
        class WindowInput:
            def viewpad_tap(self, code, symbol):
                for value in ("PRESS", "RELEASE"):
                    window.event_simulate(type=key_types[code], value=value,
                                          x=region.x+region.width//2, y=region.y+region.height//2)
                return 1
        device.native = WindowInput()
        for event_type in ("ESC", "LEFTMOUSE"):
            for value in ("PRESS", "RELEASE"):
                window.event_simulate(type=event_type, value=value, x=region.x+48, y=region.y+48)
            yield 0.35
        window.event_simulate(type="MOUSEMOVE", value="NOTHING", x=region.x+region.width//2, y=region.y+region.height//2)
    window.cursor_warp(region.x+region.width//2, region.y+region.height//2)
    bpy.context.preferences.view.smooth_view = 0
    yield 0.4
    pad.install_pad_keymap()
    bpy.utils.register_class(InputObserver)
    with bpy.context.temp_override(window=window, area=area, region=region):
        bpy.ops.wm.viewpad_input_check("INVOKE_DEFAULT")
    device.tick()
    os.write(master,b"VPAD1 READY 480x480 touch=911 address=0x5d\n")
    device.tick()
    assert device.ready
    # The first shading press in the full keypad test should select Solid.
    area.spaces.active.shading.type = "WIREFRAME"
    scene = window.scene
    scene.render.resolution_x = scene.render.resolution_y = 32
    scene.render.resolution_percentage = 100
    bpy.context.preferences.view.render_display_type = "NONE"
    bpy.app.handlers.render_complete.append(record_render)
    for key in order:
        start_frame = scene.frame_current
        sidebar_was_open = area.spaces.active.show_region_ui
        old_length = len(events)
        os.write(master, f"VPAD1 KEY {key}\n".encode())
        device.tick()
        yield 0.26
        view = area.spaces.active.region_3d
        records.append({"key": key,"event": events[-1] if len(events)>old_length else None,
                        "context": contexts[-1] if contexts else None, "view": view.view_perspective, "rotation": [round(v,3) for v in view.view_rotation],
                        "distance": round(view.view_distance,3)})
        if key == "SIDEBAR":
            assert area.spaces.active.show_region_ui != sidebar_was_open
            os.write(master, b"VPAD1 KEY SIDEBAR\n")
            device.tick()
            yield 0.25
            assert area.spaces.active.show_region_ui == sidebar_was_open
        if key == "PLAY":
            assert window.screen.is_animation_playing
            assert scene.frame_current != start_frame, "Timeline did not advance"
            os.write(master, b"VPAD1 KEY PLAY\n")
            device.tick()
            yield 0.25
            assert not window.screen.is_animation_playing
            paused_frame = scene.frame_current
            yield 0.2
            assert scene.frame_current == paused_frame and paused_frame != start_frame
        if key == "RENDER":
            deadline = time.monotonic() + 40
            while not rendered_frames and time.monotonic() < deadline:
                yield 0.25
            assert rendered_frames == [start_frame], rendered_frames
    bpy.app.handlers.render_complete.remove(record_render)
    assert records[0]["view"] == "ORTHO" and abs(records[0]["rotation"][0])>0.999, "Top view did not activate"
    assert next(r for r in records if r["key"]=="0")["view"]=="CAMERA", "Camera view did not activate"
    from mathutils import Vector
    directions = {"7": (0, 0, 1), "1": (0, -1, 0), "3": (1, 0, 0)}
    bpy.context.preferences.view.smooth_view = 350
    rv = area.spaces.active.region_3d
    for key in ("7", "1", "3"):
        axis = Vector(directions[key])
        for press, side in enumerate((1, -1, 1)):
            os.write(master, f"VPAD1 READY 480x480 touch=911\nVPAD1 KEY {key}\n".encode())
            device.tick()
            deadline = time.monotonic()+2
            saw_rotation = False
            while True:
                yield 0.02
                direction = rv.view_rotation @ Vector((0, 0, 1))
                alignment = direction.dot(axis)*side
                if alignment > 0.9999:
                    break
                saw_rotation |= -0.98 < alignment < 0.98
                assert time.monotonic()<deadline, (key, side, tuple(direction))
            if press:
                assert saw_rotation, f"{key} jumped to {side} without an intermediate orientation"
            axis_results.append([key, side])
    # Even when the second tap arrives during the fade, both actions must run.
    before = rv.view_perspective
    for delay in (0.09, 0.5):
        os.write(master, b"VPAD1 KEY 5\n")
        device.tick()
        yield delay
        if delay < 0.5:
            assert rv.view_perspective != before
    assert rv.view_perspective == before
    bpy.context.preferences.view.smooth_view = 0
    # A physical keypad press always keeps Blender's normal single-direction shortcut.
    for _ in range(2):
        device.native.viewpad_tap(85, ord("3"))
        yield 0.16
        assert ((area.spaces.active.region_3d.view_rotation @ Vector((0,0,1))).x > .999)
    shading = area.spaces.active.shading
    assert shading.type == "SOLID", shading.type
    # Include a complete wrap and a manual change in the viewport header.
    for mode in ("MATERIAL", "RENDERED", "WIREFRAME", "SOLID"):
        os.write(master, b"VPAD1 KEY SHADING\n")
        device.tick()
        yield 0.45
        assert shading.type == mode, (shading.type, mode)
        shading_results.append(mode)
    shading.type = "RENDERED"
    os.write(master, b"VPAD1 KEY SHADING\n")
    device.tick()
    yield 0.45
    assert shading.type == "WIREFRAME", shading.type
    code, symbol = pad.KEYS["SHADING"]
    device.native.viewpad_tap(code, ord(symbol))
    yield 0.2
    assert shading.type == "WIREFRAME", shading.type
    pad.remove_pad_keymap()
    finish()

runner = run_checks()
def advance():
    try:
        return next(runner)
    except StopIteration:
        return None
    except Exception:
        finish(traceback.format_exc())
        return None

bpy.app.timers.register(advance, first_interval=2.2)
