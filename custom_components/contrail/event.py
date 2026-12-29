"""Ereignis bei jedem "Ueber dir!" – praktisch als Ausloeser fuer Automationen."""
from __future__ import annotations

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ContrailConfigEntry
from .const import EVENT_OVERHEAD
from .entity import ContrailEntity


async def async_setup_entry(hass: HomeAssistant, entry: ContrailConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    async_add_entities([OverheadEvent(entry.runtime_data, "overhead_event")])


class OverheadEvent(ContrailEntity, EventEntity):
    _attr_event_types = [EVENT_OVERHEAD]

    def __init__(self, coordinator, key: str) -> None:
        super().__init__(coordinator, key)
        self._seq = (coordinator.data or {}).get("ovh_seq")   # schon vorhandene nicht melden

    @callback
    def _handle_coordinator_update(self) -> None:
        seq = self.coordinator.data.get("ovh_seq")
        if seq is not None and self._seq is not None and seq != self._seq:
            flight = self.coordinator.data.get("flight") or {}
            self._trigger_event(EVENT_OVERHEAD, {"callsign": self.coordinator.data.get("ovh_callsign"),
                                                 "model": flight.get("model") or flight.get("type")})
        self._seq = seq
        super()._handle_coordinator_update()
