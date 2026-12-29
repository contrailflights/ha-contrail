"""Auswahl: angezeigte Seite, Musik- und Lichteffekt-Modus."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ContrailConfigEntry
from .const import MODES, PAGES
from .entity import ContrailEntity


async def async_setup_entry(hass: HomeAssistant, entry: ContrailConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    c = entry.runtime_data
    async_add_entities([PageSelect(c, "page"), ModeSelect(c, "music_mode"), ModeSelect(c, "stream_mode")])


class PageSelect(ContrailEntity, SelectEntity):
    _attr_options = PAGES

    @property
    def current_option(self) -> str | None:
        page = self.coordinator.data.get("page")
        return page if page in PAGES else None

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_set(page=option)


class ModeSelect(ContrailEntity, SelectEntity):
    _attr_options = MODES
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, key: str) -> None:
        super().__init__(coordinator, key)
        self._key = key

    @property
    def current_option(self) -> str | None:
        v = self.coordinator.data.get(self._key)
        return MODES[v] if isinstance(v, int) and 0 <= v < len(MODES) else None

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_set(**{self._key: MODES.index(option)})
