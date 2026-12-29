"""Fragt den Tracker regelmaessig ab und verteilt den Zustand an alle Entitaeten."""
from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import ContrailApi, ContrailError
from .const import DOMAIN, SCAN_INTERVAL_SECONDS

_LOGGER = logging.getLogger(__name__)


class ContrailCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Ein Koordinator je Tracker."""

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: ContrailApi) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} {api.host}",
            update_interval=timedelta(seconds=SCAN_INTERVAL_SECONDS),
        )
        self.api = api

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await self.api.state()
        except ContrailError as err:
            raise UpdateFailed(str(err)) from err

    async def async_set(self, **values: Any) -> None:
        """Werte setzen und den neuen Zustand sofort uebernehmen."""
        try:
            data = await self.api.set_state(**values)
        except ContrailError as err:
            raise UpdateFailed(str(err)) from err
        self.async_set_updated_data(data)
