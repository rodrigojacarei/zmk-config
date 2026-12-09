#!/usr/bin/env python3
"""Lightweight Linux Raw HID companion for custom54 (zmk-nice-oled).

Sends system time (0xAA) and PipeWire/PulseAudio volume (0xAB) to the
keyboard's Raw HID interface (UsagePage 0xFF60, Usage 0x61).

Dependencies on Arch/Omarchy:
  pip install hidapi   (or: sudo pacman -S python-hidapi)
"""

import glob
import os
import re
import subprocess
import time
from datetime import datetime

USAGE_PAGE = 0xFF60
USAGE = 0x61
REPORT_SIZE = 32


def get_volume() -> int:
    try:
        env = os.environ.copy()
        sudo_uid = env.get("SUDO_UID")
        if sudo_uid and "XDG_RUNTIME_DIR" not in env:
            env["XDG_RUNTIME_DIR"] = f"/run/user/{sudo_uid}"
            env.setdefault("DBUS_SESSION_BUS_ADDRESS", f"unix:path=/run/user/{sudo_uid}/bus")
        out = subprocess.check_output(
            ["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"],
            stderr=subprocess.DEVNULL,
            text=True,
            env=env,
        )
        m = re.search(r"([0-9.]+)", out)
        if m:
            vol = int(round(float(m.group(1)) * 100))
            if "MUTED" in out:
                return 0
            return max(0, min(100, vol))
    except Exception:
        pass
    return 0


def find_hid_device():
    try:
        import hid  # type: ignore

        for d in hid.enumerate():
            if d.get("usage_page") == USAGE_PAGE and d.get("usage") == USAGE:
                dev = hid.device()
                dev.open_path(d["path"])
                return ("hidapi", dev)
    except ImportError:
        pass

    # Fallback: scan /sys/class/hidraw for custom54 / ZMK with 0xFF60 report descriptor
    for sys_path in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
        uevent_path = os.path.join(sys_path, "device/uevent")
        rdesc_path = os.path.join(sys_path, "device/report_descriptor")
        try:
            with open(uevent_path, "r", errors="ignore") as f:
                uevent = f.read()
            with open(rdesc_path, "rb") as f:
                rdesc = f.read()
            # Usage Page (Vendor Defined 0xFF60): 06 60 FF
            if b"\x06\x60\xff" in rdesc and ("custom54" in uevent.lower() or "zmk" in uevent.lower()):
                dev_path = os.path.join("/dev", os.path.basename(sys_path))
                fd = os.open(dev_path, os.O_RDWR | os.O_NONBLOCK)
                return ("hidraw", fd)
        except Exception:
            continue
    return None


def send_packet(conn, data: list[int]):
    kind, handle = conn
    pkt = bytes([0x00] + data + [0x00] * (REPORT_SIZE - len(data)))
    if kind == "hidapi":
        handle.write(pkt)
    else:
        os.write(handle, pkt)


def main():
    print("Procurando teclado ZMK Raw HID (custom54)...")
    conn = None
    last_min = -1
    last_vol = -1

    while True:
        if conn is None:
            conn = find_hid_device()
            if conn is None:
                time.sleep(3)
                continue
            print("Conectado ao teclado via Raw HID!")
            last_min = -1
            last_vol = -1

        try:
            now = datetime.now()
            if now.minute != last_min:
                send_packet(conn, [0xAA, now.hour, now.minute])
                last_min = now.minute

            vol = get_volume()
            if vol != last_vol:
                send_packet(conn, [0xAB, vol])
                last_vol = vol
        except Exception as e:
            print(f"Conexão perdida ({e}), reconectando...")
            try:
                if conn[0] == "hidapi":
                    conn[1].close()
                else:
                    os.close(conn[1])
            except Exception:
                pass
            conn = None

        time.sleep(1)


if __name__ == "__main__":
    main()
