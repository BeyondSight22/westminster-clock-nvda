# Westminster Clock: quarter chimes and hour strikes.
import datetime
import os

import config
import globalPluginHandler
import nvwave
import scriptHandler
import ui
import wx

SOUNDS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sounds")

config.conf.spec["westminsterClock"] = {
    "enabled": "boolean(default=True)",
}


def _play(name):
    path = os.path.join(SOUNDS, name + ".wav")
    if os.path.exists(path):
        nvwave.playWaveFile(path, asynchronous=True)


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    __gestures = {
        "kb:NVDA+alt+t": "time",
        "kb:NVDA+alt+shift+t": "toggle",
    }

    def __init__(self):
        super().__init__()
        self._last = None
        self._timer = wx.CallLater(5000, self._check)

    def terminate(self):
        if self._timer:
            self._timer.Stop()
        super().terminate()

    def _check(self):
        self._timer = wx.CallLater(10000, self._check)
        if not config.conf["westminsterClock"]["enabled"]:
            return
        now = datetime.datetime.now()
        if now.hour >= 22 or now.hour < 7:
            return
        if now.minute not in (0, 15, 30, 45) or now.second > 20:
            return
        key = (now.date(), now.hour, now.minute)
        if key == self._last:
            return
        self._last = key
        quarter = {15: 1, 30: 2, 45: 3, 0: 4}[now.minute]
        _play("quarter%d" % quarter)
        if now.minute == 0:
            strikes = now.hour % 12 or 12
            # Fourth sequence runs about 15 seconds; strikes follow.
            for i in range(strikes):
                wx.CallLater(15500 + i * 1600, _play, "strike")

    def script_time(self, gesture):
        now = datetime.datetime.now()
        if scriptHandler.getLastScriptRepeatCount() > 0:
            quarter = now.minute // 15 + 1
            ui.message("Test chime")
            _play("quarter%d" % quarter)
        else:
            ui.message(now.strftime("%I:%M %p").lstrip("0"))
    script_time.__doc__ = "Speak the time; twice plays a test Westminster chime"

    def script_toggle(self, gesture):
        enabled = not config.conf["westminsterClock"]["enabled"]
        config.conf["westminsterClock"]["enabled"] = enabled
        ui.message("Westminster chimes on" if enabled else "Westminster chimes off")
    script_toggle.__doc__ = "Turn Westminster chimes on or off"
