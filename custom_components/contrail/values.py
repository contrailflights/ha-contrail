"""Schickt die Zustaende ausgewaehlter Entitaeten an den Tracker (Smart-Home-Seite)."""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import CALLBACK_TYPE, Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.helpers.event import async_call_later, async_track_state_change_event, async_track_time_interval

from .api import ContrailApi, ContrailError
from .const import PUSH_FULL_SECONDS

_LOGGER = logging.getLogger(__name__)


def _value(state: State | None) -> dict[str, str]:
    if state is None:
        return {"s": STATE_UNAVAILABLE, "u": "", "n": ""}
    unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT) or ""
    return {"s": str(state.state)[:23], "u": str(unit)[:9], "n": str(state.name or "")[:27]}


class ValuePusher:
    """Beobachtet die Entitaeten und sendet Aenderungen gebuendelt (hoechstens einmal pro Sekunde)."""

    def __init__(self, hass: HomeAssistant, api: ContrailApi, entity_ids: list[str]) -> None:
        self.hass = hass
        self.api = api
        self.entity_ids = list(entity_ids)
        self._pending: set[str] = set()
        self._unsubs: list[CALLBACK_TYPE] = []
        self._timer: CALLBACK_TYPE | None = None

    async def async_start(self) -> None:
        if not self.entity_ids:
            return
        self._unsubs.append(async_track_state_change_event(self.hass, self.entity_ids, self._changed))
        self._unsubs.append(async_track_time_interval(self.hass, self._push_all, timedelta(seconds=PUSH_FULL_SECONDS)))
        await self._push_all()

    @callback
    def async_stop(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        if self._timer:
            self._timer()
            self._timer = None

    @callback
    def _changed(self, event: Event[EventStateChangedData]) -> None:
        self._pending.add(event.data["entity_id"])
        if self._timer is None:
            self._timer = async_call_later(self.hass, 1, self._flush)

    async def _flush(self, _now=None) -> None:
        self._timer = None
        ids, self._pending = self._pending, set()
        await self._send(ids)

    async def _push_all(self, _now=None) -> None:
        await self._send(self.entity_ids)

    async def _send(self, ids) -> None:
        if not ids:
            return
        payload = {}
        for entity_id in ids:
            value = _value(self.hass.states.get(entity_id))
            if value["s"] == STATE_UNKNOWN:
                value["s"] = "unknown"
            payload[entity_id] = value
        try:
            await self.api.push_values(payload)
        except ContrailError as err:
            _LOGGER.debug("Werte nicht gesendet: %s", err)
