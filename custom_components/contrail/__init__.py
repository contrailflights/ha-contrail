"""contrail.flights – LED-Flugzeug-Anzeige in Home Assistant."""
from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .api import ContrailApi, ContrailError
from .const import CONF_ENTITIES, DOMAIN, ICONS, SERVICE_NOTIFY
from .coordinator import ContrailCoordinator
from .values import ValuePusher

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.EVENT,
    Platform.LIGHT,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.UPDATE,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type ContrailConfigEntry = ConfigEntry[ContrailCoordinator]

NOTIFY_SCHEMA = vol.Schema(
    {
        vol.Required("device_id"): vol.All(cv.ensure_list, [cv.string]),
        vol.Required("message"): cv.string,
        vol.Optional("title", default=""): cv.string,
        vol.Optional("icon", default="info"): vol.In(ICONS),
        vol.Optional("color"): vol.Any(cv.string, [vol.Coerce(int)]),
        vol.Optional("duration", default=10): vol.All(vol.Coerce(int), vol.Range(min=3, max=300)),
        vol.Optional("priority", default=False): cv.boolean,
    }
)


def _color_hex(value) -> str | None:
    """Farbe aus '#RRGGBB' oder [r, g, b] (Farbwaehler) als '#RRGGBB'."""
    if value is None:
        return None
    if isinstance(value, list) and len(value) == 3:
        return "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, int(v))) for v in value))
    text = str(value).strip()
    if len(text) == 7 and text.startswith("#"):
        return text.upper()
    raise ServiceValidationError(f"Farbe ungueltig: {value}")


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Aktion contrail.notify registrieren (einmal fuer alle Tracker)."""

    async def handle_notify(call: ServiceCall) -> None:
        registry = dr.async_get(hass)
        payload = {
            "text": call.data["message"],
            "title": call.data.get("title", ""),
            "icon": call.data.get("icon", "info"),
            "sec": call.data.get("duration", 10),
            "prio": call.data.get("priority", False),
        }
        color = _color_hex(call.data.get("color"))
        if color:
            payload["color"] = color
        targets = []
        for device_id in call.data["device_id"]:
            device = registry.async_get(device_id)
            if device is None:
                raise ServiceValidationError(f"Geraet {device_id} unbekannt")
            for entry_id in device.config_entries:
                entry = hass.config_entries.async_get_entry(entry_id)
                if entry and entry.domain == DOMAIN and entry.state is ConfigEntryState.LOADED:
                    coordinator = getattr(entry, "runtime_data", None)
                    if coordinator:
                        targets.append(coordinator)
        if not targets:
            raise ServiceValidationError("Kein contrail-Tracker ausgewaehlt")
        for coordinator in targets:
            try:
                await coordinator.api.notify(payload)
            except ContrailError as err:
                raise HomeAssistantError(str(err)) from err

    hass.services.async_register(DOMAIN, SERVICE_NOTIFY, handle_notify, schema=NOTIFY_SCHEMA)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ContrailConfigEntry) -> bool:
    api = ContrailApi(async_get_clientsession(hass), entry.data[CONF_HOST])
    coordinator = ContrailCoordinator(hass, entry, api)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    # Smart-Home-Seite: ausgewaehlte Entitaeten an den Tracker senden
    pusher = ValuePusher(hass, api, entry.options.get(CONF_ENTITIES, []))
    await pusher.async_start()
    entry.async_on_unload(pusher.async_stop)
    entry.async_on_unload(entry.add_update_listener(_options_updated))
    return True


async def _options_updated(hass: HomeAssistant, entry: ContrailConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ContrailConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
