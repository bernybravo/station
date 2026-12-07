"""Reading taps from a Linux touchscreen without a desktop (Raspberry Pi)."""


class TouchInput:
    """Finds the touchscreen and turns its raw events into one ``(x, y)`` per tap."""

    def __init__(self):
        """Look for the touchscreen (a device whose name contains ``MPI700``).

        ``evdev`` is imported here, not at the top of the file, so the PC and the Mac only
        need it when this class is actually used. If no device is found, ``read`` returns None.
        """
        import evdev
        self.evdev = evdev
        self.device = None
        for path in evdev.list_devices():
            if "MPI700" in evdev.InputDevice(path).name:
                self.device = evdev.InputDevice(path)

        # The screen only sends a coordinate when it changes, so the last ones are remembered.
        self.x = 0
        self.y = 0
        self.pressed = False

    def read(self):
        """Return the newest tap as ``(x, y)`` in screen pixels, or None. Never blocks.

        A tap is complete when the finger is down and the report ends (``EV_SYN``). Positions
        are capped at the last pixel of the 1024x600 screen.
        """
        tap = None
        if self.device is None:
            return None
        ec = self.evdev.ecodes
        try:
            for event in self.device.read():
                if event.type == ec.EV_ABS and event.code == ec.ABS_X:
                    self.x = event.value
                elif event.type == ec.EV_ABS and event.code == ec.ABS_Y:
                    self.y = event.value
                elif event.type == ec.EV_KEY and event.code == ec.BTN_TOUCH and event.value == 1:
                    self.pressed = True
                elif event.type == ec.EV_SYN and self.pressed:
                    tap = (min(self.x, 1023), min(self.y, 599))
                    self.pressed = False
        except BlockingIOError:
            pass  # nothing is waiting right now
        return tap
