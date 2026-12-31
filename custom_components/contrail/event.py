"""Ereignis bei jedem "Ueber dir!" – praktisch als Ausloeser fuer Automationen."""
from __future__ import annotations

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ContrailConfigEntry
from .const import EVENT_OVERHEAD, EVENT_SPECIAL
from .entity import ContrailEntity


async def async_setup_entry(hass: HomeAssistant, entry: ContrailConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    async_add_entities([OverheadEvent(entry.runtime_data, "overhead_event"), SpecialEvent(entry.runtime_data, "special_event")])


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


GROUPS = {"E": "emergency", "G": "government", "M": "military", "R": "police_rescue", "H": "historic",
          "C": "special", "S": "special_livery", "X": "rare_type", "F": "first_type"}


class SpecialEvent(ContrailEntity, EventEntity):
    """Besonderer Flug (Notfall, Regierung, Militaer, Sonderlackierung, seltener Typ ...)."""
    _attr_event_types = [EVENT_SPECIAL]

    def __init__(self, coordinator, key: str) -> None:
        super().__init__(coordinator, key)
        self._seq = (coordinator.data or {}).get("special_seq")

    @callback
    def _handle_coordinator_update(self) -> None:
        d = self.coordinator.data or {}
        seq = d.get("special_seq")
        if seq is not None and self._seq is not None and seq != self._seq:
            g = d.get("special_group") or ""
            self._trigger_event(EVENT_SPECIAL, {"category": GROUPS.get(g, g), "callsign": d.get("special_callsign"),
                                                "label": d.get("special_label") or None, "model": d.get("special_model") or None})
        self._seq = seq
        super()._handle_coordinator_update()
