"""Einrichtung: automatisch gefunden (Zeroconf) oder per IP-Adresse."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.const import CONF_HOST
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo

from .api import ContrailApi, ContrailError
from .const import CONF_ENTITIES, DOMAIN


def _title(mac: str) -> str:
    return "contrail " + mac.replace(":", "")[-4:].upper()


class ContrailConfigFlow(ConfigFlow, domain=DOMAIN):
    """Config-Flow fuer contrail.flights."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return ContrailOptionsFlow()

    def __init__(self) -> None:
        self._host: str | None = None
        self._mac: str | None = None

    async def _probe(self, host: str) -> str:
        """Tracker abfragen; liefert die MAC-Adresse (eindeutige ID)."""
        api = ContrailApi(async_get_clientsession(self.hass), host)
        data = await api.state()
        mac = str(data.get("id", "")).lower()
        if not mac:
            raise ContrailError("keine Geraete-ID")
        return mac

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            try:
                mac = await self._probe(host)
            except ContrailError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(mac)
                self._abort_if_unique_id_configured(updates={CONF_HOST: host})
                return self.async_create_entry(title=_title(mac), data={CONF_HOST: host})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_HOST, default="contrail.local"): str}),
            errors=errors,
        )

    async def async_step_zeroconf(self, discovery_info: ZeroconfServiceInfo) -> ConfigFlowResult:
        host = discovery_info.host
        mac = str(discovery_info.properties.get("id", "")).lower()
        if not mac:
            try:
                mac = await self._probe(host)
            except ContrailError:
                return self.async_abort(reason="cannot_connect")
        await self.async_set_unique_id(mac)
        self._abort_if_unique_id_configured(updates={CONF_HOST: host})
        self._host, self._mac = host, mac
        self.context["title_placeholders"] = {"name": _title(mac)}
        return await self.async_step_zeroconf_confirm()

    async def async_step_zeroconf_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        assert self._host and self._mac
        if user_input is not None:
            return self.async_create_entry(title=_title(self._mac), data={CONF_HOST: self._host})
        return self.async_show_form(
            step_id="zeroconf_confirm",
            description_placeholders={"name": _title(self._mac), "host": self._host},
        )


class ContrailOptionsFlow(OptionsFlow):
    """Optionen: welche Entitaeten auf der Smart-Home-Seite zur Verfuegung stehen."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data={CONF_ENTITIES: user_input.get(CONF_ENTITIES, [])})
        current = self.config_entry.options.get(CONF_ENTITIES, [])
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {vol.Optional(CONF_ENTITIES, default=current): selector.EntitySelector(
                    selector.EntitySelectorConfig(multiple=True))}
            ),
        )
