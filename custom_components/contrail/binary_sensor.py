"""Binaersensor: gerade ist ein Flugzeug "ueber dir"."""
from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ContrailConfigEntry
from .entity import ContrailEntity


async def async_setup_entry(hass: HomeAssistant, entry: ContrailConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    async_add_entities([OverheadSensor(entry.runtime_data, "overhead_active")])


class OverheadSensor(ContrailEntity, BinarySensorEntity):
    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data.get("ovh_active"))

    @property
    def extra_state_attributes(self) -> dict:
        return {"callsign": self.coordinator.data.get("ovh_callsign") or None}
