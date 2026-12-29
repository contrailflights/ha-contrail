"""Gemeinsame Basis aller contrail-Entitaeten."""
from __future__ import annotations

from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import BOARDS, DOMAIN, MANUFACTURER
from .coordinator import ContrailCoordinator


class ContrailEntity(CoordinatorEntity[ContrailCoordinator]):
    """Ordnet jede Entitaet dem Geraet (Tracker) zu."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: ContrailCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        mac = entry.unique_id or entry.entry_id
        self._attr_unique_id = f"{mac}_{key}"
        self._attr_translation_key = key
        data = coordinator.data or {}
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, mac)},
            connections={(CONNECTION_NETWORK_MAC, mac.lower())} if ":" in mac else set(),
            manufacturer=MANUFACTURER,
            model=BOARDS.get(data.get("board", ""), "contrail.flights"),
            name=entry.title,
            sw_version=data.get("fw"),
            configuration_url=f"http://{coordinator.api.host}/",
        )
