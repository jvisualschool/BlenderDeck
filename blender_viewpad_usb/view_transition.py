"""Blend the old viewport into a native projection or local-view change."""
import time

import bpy
import gpu
from gpu_extras.batch import batch_for_shader


_transitions = {}


def _blend_shader():
    # The framebuffer already contains display colors. Copy its RGB without
    # color management and use the fade itself as the only source of alpha.
    info = gpu.types.GPUShaderCreateInfo()
    uv = gpu.types.GPUStageInterfaceInfo("viewpad_uv")
    uv.smooth('VEC2', "uv")
    info.vertex_in(0, 'VEC2', "position")
    info.vertex_out(uv)
    info.push_constant('FLOAT', "opacity")
    info.sampler(0, 'FLOAT_2D', "image")
    info.fragment_out(0, 'VEC4', "outColor")
    info.vertex_source("void main() { uv = position * 0.5 + 0.5; gl_Position = vec4(position, 0, 1); }")
    info.fragment_source("void main() { outColor = vec4(texture(image, uv).rgb, opacity); }")
    return gpu.shader.create_from_info(info)


class _ViewTransition:
    def __init__(self, context, operator, duration):
        self.window, self.area, self.region = context.window, context.area, context.region
        self.key = self.region.as_pointer()
        self.space = context.space_data
        self.operator = operator
        self.duration = duration
        self.requested = time.monotonic()
        self.started = None
        self.texture = None
        self.capture_failed = False
        self.handler = bpy.types.SpaceView3D.draw_handler_add(self.draw, (), 'WINDOW', 'POST_PIXEL')
        self.timer = self.tick

    def draw(self):
        context = bpy.context
        if context.region != self.region or self.capture_failed:
            return
        try:
            if self.texture is None:
                frame = gpu.state.active_framebuffer_get()
                x, y, w, h = gpu.state.viewport_get()
                pixels = frame.read_color(x, y, w, h, 4, 0, 'FLOAT')
                self.texture = gpu.types.GPUTexture((w, h), format='RGBA8', data=pixels)
                self.shader = _blend_shader()
                self.batch = batch_for_shader(self.shader, 'TRI_STRIP', {
                    "position": ((-1,-1), (1,-1), (-1,1), (1,1)),
                })
            if self.started is None:
                return
            progress = min(1.0, (time.monotonic()-self.started)/self.duration)
            opacity = 1.0-progress*progress*(3.0-2.0*progress)
            previous = gpu.state.blend_get()
            try:
                gpu.state.blend_set('ALPHA')
                self.shader.bind()
                self.shader.uniform_sampler("image", self.texture)
                self.shader.uniform_float("opacity", opacity)
                self.batch.draw(self.shader)
            finally:
                gpu.state.blend_set(previous)
        except (RuntimeError, ValueError, TypeError, BufferError, MemoryError) as error:
            self.capture_failed = True
            print("Viewpad transition:", error)

    def apply(self):
        if self.started is None:
            self.started = time.monotonic()
            with bpy.context.temp_override(window=self.window, area=self.area, region=self.region):
                if self.operator.poll():
                    self.operator('INVOKE_DEFAULT')

    def tick(self):
        try:
            if self.area.spaces.active != self.space or self.region not in self.area.regions[:]:
                self.close()
                return None
            if self.texture is not None or self.capture_failed or time.monotonic()-self.requested >= 0.12:
                self.apply()
                if self.texture is None or self.capture_failed or time.monotonic()-self.started >= self.duration:
                    self.close()
                    return None
            self.area.tag_redraw()
            return 1/60
        except (ReferenceError, RuntimeError, TypeError):
            self.close()
            return None

    def close(self):
        _transitions.pop(self.key, None)
        bpy.types.SpaceView3D.draw_handler_remove(self.handler, 'WINDOW')
        self.texture = None
        try:
            self.area.tag_redraw()
        except ReferenceError:
            pass


def blend_view(context, operator):
    key = context.region.as_pointer()
    previous = _transitions.get(key)
    if previous:
        bpy.app.timers.unregister(previous.timer)
        try:
            previous.apply()
        finally:
            previous.close()
    view = context.preferences.view
    if not view.smooth_view or view.use_reduce_motion:
        return operator('INVOKE_DEFAULT')
    transition = _ViewTransition(context, operator, view.smooth_view/1000)
    _transitions[key] = transition
    context.area.tag_redraw()
    bpy.app.timers.register(transition.timer, persistent=True)
    return {'FINISHED'}


def clear_transitions():
    for transition in list(_transitions.values()):
        if bpy.app.timers.is_registered(transition.timer):
            bpy.app.timers.unregister(transition.timer)
        transition.close()
