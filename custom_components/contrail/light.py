"""Das Panel als Licht: an/aus und Helligkeit."""
from __future__ import annotations

from typing import Any

from homeassistant.components.light import ATTR_BRIGHTNESS, ColorMode, LightEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ContrailConfigEntry
from .entity import ContrailEntity


async def async_setup_entry(hass: HomeAssistant, entry: ContrailConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    async_add_entities([ContrailLight(entry.runtime_data, "panel")])


class ContrailLight(ContrailEntity, LightEntity):
    _attr_color_mode = ColorMode.BRIGHTNESS
    _attr_supported_color_modes = {ColorMode.BRIGHTNESS}
    _attr_name = None  # Name des Geraets

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data.get("on"))

    @property
    def brightness(self) -> int:
        return round(int(self.coordinator.data.get("bri", 30)) * 255 / 100)

    async def async_turn_on(self, **kwargs: Any) -> None:
        values: dict[str, Any] = {"on": True}
        if ATTR_BRIGHTNESS in kwargs:
            values["bri"] = max(1, round(kwargs[ATTR_BRIGHTNESS] * 100 / 255))
            values["bri_save"] = True
        await self.coordinator.async_set(**values)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set(on=False)
