"""Knopf: naechste Seite."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ContrailConfigEntry
from .entity import ContrailEntity


async def async_setup_entry(hass: HomeAssistant, entry: ContrailConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    async_add_entities([NextPageButton(entry.runtime_data, "next_page")])


class NextPageButton(ContrailEntity, ButtonEntity):
    async def async_press(self) -> None:
        await self.coordinator.async_set(page="next")
