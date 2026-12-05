class TouchInput:
    def __init__(self):
        import evdev 
        self.evdev = evdev
        self.device = None
        for path in evdev.list_devices():
            if "MPI700" in evdev.InputDevice(path).name:
                self.device = evdev.InputDevice(path)

        self.x = 0 
        self.y = 0
        self.pressed = False 

    def read(self):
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
            pass
        return tap
