"""Draft decoders. Transport and runtime authorization stay outside this file."""

import json

DECODERS = {}


def decode(capability, payload):
    if capability not in DECODERS:
        raise ValueError("Unimplemented capability")
    if not isinstance(payload, bytes) or len(payload) > 65536:
        raise ValueError("Invalid input")
    out = DECODERS[capability](payload)
    if not isinstance(out, dict) or not out:
        raise ValueError("Expected a nonempty evidence object")
    json.dumps(out, allow_nan=False)
    return out


def button_event(payload):
    msg = json.loads(payload)
    if not isinstance(msg, dict) or msg.get("type") != "button_press":
        raise ValueError("Expected a button_press event")
    key = msg.get("buttonId", "unknown")
    kind = msg.get("pressType", "short")
    if not all(isinstance(x, str) and 0 < len(x) <= 64 for x in (key, kind)):
        raise ValueError("Invalid event fields")
    return {"buttonId": key, "pressType": kind}


DECODERS["button.events"] = button_event
