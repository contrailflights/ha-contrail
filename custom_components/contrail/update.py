"""Firmware-Stand: zeigt an, wenn die Verwaltung neuere Firmware bereithaelt.

Installiert wird wie gewohnt vom Tracker selbst (automatisch oder per Knopf in seiner Weboberflaeche).
"""
from __future__ import annotations

from homeassistant.components.update import UpdateEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ContrailConfigEntry
from .entity import ContrailEntity


async def async_setup_entry(hass: HomeAssistant, entry: ContrailConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    async_add_entities([FirmwareUpdate(entry.runtime_data, "firmware")])


class FirmwareUpdate(ContrailEntity, UpdateEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def installed_version(self) -> str | None:
        return self.coordinator.data.get("fw")

    @property
    def latest_version(self) -> str | None:
        return self.coordinator.data.get("fw_avail") or self.installed_version

    @property
    def release_url(self) -> str | None:
        return f"http://{self.coordinator.api.host}/#system"
