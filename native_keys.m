#import <Cocoa/Cocoa.h>

// Deliver native keypad events inside Blender's own event queue. Physical
// modifiers and the current editor keep their normal Blender behavior.
int viewpad_tap(unsigned short code, unsigned short symbol) {
    NSWindow *window = NSApp.keyWindow;
    if (!NSApp.active || !window || !NSThread.isMainThread) return 0;
    NSString *text = [NSString stringWithCharacters:&symbol length:1];
    NSEventModifierFlags flags = [NSEvent modifierFlags] | NSEventModifierFlagNumericPad;
    for (int i = 0; i < 2; ++i) {
        NSEvent *event = [NSEvent keyEventWithType:(i ? NSEventTypeKeyUp : NSEventTypeKeyDown)
            location:window.mouseLocationOutsideOfEventStream modifierFlags:flags
            timestamp:NSProcessInfo.processInfo.systemUptime windowNumber:window.windowNumber
            context:nil characters:text charactersIgnoringModifiers:text isARepeat:NO keyCode:code];
        [NSApp postEvent:event atStart:NO];
    }
    return 1;
}
