"""Sensoren: Fluege in der Naehe und der gerade angezeigte Flug."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import re
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ContrailConfigEntry
from .entity import ContrailEntity


def _flight(data: dict, key: str) -> Any:
    return (data.get("flight") or {}).get(key) or None


def _number(text: Any) -> float | None:
    """'24000ft' -> 24000, '8km' -> 8 (Einheit steht in der Firmware im Text)."""
    if not text:
        return None
    m = re.search(r"-?\d+(?:[.,]\d+)?", str(text))
    return float(m.group(0).replace(",", ".")) if m else None


def _unit(text: Any) -> str | None:
    if not text:
        return None
    m = re.search(r"[A-Za-z/]+$", str(text).strip())
    return m.group(0) if m else None


@dataclass(frozen=True, kw_only=True)
class ContrailSensorDescription(SensorEntityDescription):
    value: Callable[[dict], Any]
    unit_from: str | None = None   # Einheit aus dem Text der Firmware uebernehmen


SENSORS = [
    ContrailSensorDescription(key="flights", value=lambda d: d.get("flights"), state_class=SensorStateClass.MEASUREMENT),
    ContrailSensorDescription(key="callsign", value=lambda d: _flight(d, "callsign")),
    ContrailSensorDescription(key="airline", value=lambda d: _flight(d, "airline")),
    ContrailSensorDescription(key="aircraft", value=lambda d: _flight(d, "model") or _flight(d, "type")),
    ContrailSensorDescription(
        key="route",
        value=lambda d: f"{_flight(d, 'origin')} → {_flight(d, 'dest')}" if _flight(d, "origin") and _flight(d, "dest") else None,
    ),
    ContrailSensorDescription(key="altitude", value=lambda d: _number(_flight(d, "alt")), unit_from="alt",
                              state_class=SensorStateClass.MEASUREMENT),
    ContrailSensorDescription(key="distance", value=lambda d: _number(_flight(d, "dist")), unit_from="dist",
                              state_class=SensorStateClass.MEASUREMENT),
    ContrailSensorDescription(key="page_shown", value=lambda d: d.get("page")),
    # Statistik (ab Firmware 0.28): Zaehler auf dem Tracker
    ContrailSensorDescription(key="seen_today", value=lambda d: d.get("seen_today"), state_class=SensorStateClass.MEASUREMENT),
    ContrailSensorDescription(key="seen_month", value=lambda d: d.get("seen_month"), state_class=SensorStateClass.MEASUREMENT),
]


async def async_setup_entry(hass: HomeAssistant, entry: ContrailConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    async_add_entities(ContrailSensor(entry.runtime_data, desc) for desc in SENSORS)


class ContrailSensor(ContrailEntity, SensorEntity):
    entity_description: ContrailSensorDescription

    def __init__(self, coordinator, description: ContrailSensorDescription) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        return self.entity_description.value(self.coordinator.data)

    @property
    def native_unit_of_measurement(self) -> str | None:
        if self.entity_description.unit_from:
            return _unit(_flight(self.coordinator.data, self.entity_description.unit_from))
        return None

    @property
    def extra_state_attributes(self) -> dict | None:
        if self.entity_description.key == "callsign":
            f = self.coordinator.data.get("flight") or {}
            return {k: f.get(k) for k in ("airline", "model", "type", "origin", "dest", "alt", "speed", "dist", "country", "icao24")}
        return None
