"""Schalter: welche Seiten im Wechsel laufen, "Ueber dir!"-Hinweis."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ContrailConfigEntry
from .entity import ContrailEntity

KEYS = ["page_flights", "page_radar", "page_clock", "page_home", "page_stats", "page_airport", "overhead"]


async def async_setup_entry(hass: HomeAssistant, entry: ContrailConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    async_add_entities([ContrailSwitch(entry.runtime_data, k) for k in KEYS])


class ContrailSwitch(ContrailEntity, SwitchEntity):
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, key: str) -> None:
        super().__init__(coordinator, key)
        self._key = key

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data.get(self._key))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set(**{self._key: True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set(**{self._key: False})
