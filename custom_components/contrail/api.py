"""Kleiner HTTP-Client fuer die lokale Schnittstelle des Trackers."""
from __future__ import annotations

import asyncio
from typing import Any

import aiohttp


class ContrailError(Exception):
    """Tracker nicht erreichbar oder Antwort ungueltig."""


class ContrailApi:
    """Spricht mit http://<host>/api/state und /api/notify."""

    def __init__(self, session: aiohttp.ClientSession, host: str) -> None:
        self._session = session
        self.host = host

    async def _request(self, method: str, path: str, payload: dict | None = None) -> dict[str, Any]:
        url = f"http://{self.host}{path}"
        try:
            async with asyncio.timeout(8):
                async with self._session.request(method, url, json=payload) as resp:
                    if resp.status >= 400:
                        raise ContrailError(f"{path}: HTTP {resp.status}")
                    try:
                        return await resp.json(content_type=None)
                    except (ValueError, aiohttp.ContentTypeError) as err:
                        raise ContrailError(f"{path}: keine gueltige Antwort") from err
        except (aiohttp.ClientError, TimeoutError) as err:
            raise ContrailError(f"{self.host} nicht erreichbar: {err}") from err

    async def state(self) -> dict[str, Any]:
        """Zustand: an/aus, Helligkeit, Seite, Schalter, Flug, Firmware."""
        return await self._request("GET", "/api/state")

    async def set_state(self, **values: Any) -> dict[str, Any]:
        """Werte setzen, z. B. on=False, bri=40, page="radar", page_radar=True."""
        return await self._request("POST", "/api/state", values)

    async def push_values(self, entities: dict[str, dict[str, str]]) -> None:
        """Zustaende fuer die Smart-Home-Seite: {"sensor.x": {"s": "21.4", "u": "°C", "n": "Wohnzimmer"}}."""
        await self._request("POST", "/api/ha/values", {"entities": entities})

    async def notify(self, payload: dict[str, Any]) -> None:
        """Meldung auf dem Panel anzeigen."""
        await self._request("POST", "/api/notify", payload)
