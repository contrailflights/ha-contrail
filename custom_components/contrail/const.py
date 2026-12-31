"""Konstanten der contrail.flights-Integration."""
from __future__ import annotations

DOMAIN = "contrail"
MANUFACTURER = "contrail.flights"
SCAN_INTERVAL_SECONDS = 5

# Seiten, wie die Firmware sie in /api/state meldet und annimmt
PAGES = ["flights", "radar", "clock", "home", "stats", "airport", "music", "stream"]
# Modi fuer Musik und Lichteffekte (0 = aus, 1 = im Wechsel, 2 = Vorrang)
MODES = ["off", "rotate", "priority"]

ICONS = [
    "info", "bell", "warn", "door", "window", "wash", "rain",
    "trash", "mail", "power", "car", "home", "check", "thermo",
]

BOARDS = {"hub75s3": "HUB75-Controller-S3", "mps3": "ESP32-S3 (andere Module)"}

SERVICE_NOTIFY = "notify"
EVENT_OVERHEAD = "overhead"
EVENT_SPECIAL = "special_flight"

CONF_ENTITIES = "entities"
PUSH_FULL_SECONDS = 60          # alle Werte regelmaessig neu senden (z. B. nach Neustart des Trackers)
