"""Set up Brew Board from the user interface."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from yarl import URL

from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryData,
    ConfigSubentryFlow,
    SubentryFlowResult,
)
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    COLORS,
    CONF_BREWFATHER_URL,
    CONF_COLOR,
    CONF_GRAVITY,
    CONF_INTERVAL,
    CONF_NUMBER,
    CONF_TAP_COUNT,
    CONF_TEMPERATURE,
    CONF_TIMEOUT,
    DEFAULT_INTERVAL,
    DEFAULT_TIMEOUT,
    DOMAIN,
    EXPORT_URLS,
    MAX_TAPS,
    MIN_INTERVAL,
    SUBENTRY_FERMENTER,
    SUBENTRY_TAP,
)


def _box(minimum: int, maximum: int, unit: str | None = None) -> vol.All:
    config = selector.NumberSelectorConfig(min=minimum, max=maximum, step=1, mode=selector.NumberSelectorMode.BOX)
    if unit:
        config["unit_of_measurement"] = unit
    return vol.All(selector.NumberSelector(config), vol.Coerce(int))


def _tap(number: int, title: str) -> ConfigSubentryData:
    return ConfigSubentryData(
        subentry_type=SUBENTRY_TAP, title=title, data={CONF_NUMBER: number}, unique_id=f"tap_{number}"
    )


class BrewBoardConfigFlow(ConfigFlow, domain=DOMAIN):
    """First set up: a name and a number of taps."""

    VERSION = 1

    @classmethod
    @callback
    def async_get_supported_subentry_types(cls, config_entry: ConfigEntry) -> dict[str, type[ConfigSubentryFlow]]:
        """Return what can be added afterwards."""
        return {SUBENTRY_TAP: TapFlow, SUBENTRY_FERMENTER: FermenterFlow}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask for the name and the number of taps."""
        if user_input is not None:
            word = "Fût" if self.hass.config.language == "fr" else "Tap"
            return self.async_create_entry(
                title=user_input[CONF_NAME],
                data={},
                subentries=[_tap(n, f"{word} {n}") for n in range(1, user_input[CONF_TAP_COUNT] + 1)],
            )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_NAME, default="Brew Board"): selector.TextSelector(),
                    vol.Required(CONF_TAP_COUNT, default=4): _box(0, MAX_TAPS),
                }
            ),
        )


class TapFlow(ConfigSubentryFlow):
    """Add or rename a tap."""

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Add a tap."""
        used = {s.data[CONF_NUMBER] for s in self._get_entry().get_subentries_of_type(SUBENTRY_TAP)}
        errors = {}
        if user_input is not None:
            if (number := user_input[CONF_NUMBER]) in used:
                errors[CONF_NUMBER] = "number_used"
            else:
                return self.async_create_entry(
                    title=user_input[CONF_NAME], data={CONF_NUMBER: number}, unique_id=f"tap_{number}"
                )
        free = next((n for n in range(1, MAX_TAPS + 1) if n not in used), None)
        if free is None:
            return self.async_abort(reason="too_many_taps")
        word = "Fût" if self.hass.config.language == "fr" else "Tap"
        schema = vol.Schema(
            {vol.Required(CONF_NUMBER): _box(1, MAX_TAPS), vol.Required(CONF_NAME): selector.TextSelector()}
        )
        suggested = user_input or {CONF_NUMBER: free, CONF_NAME: f"{word} {free}"}
        return self.async_show_form(
            step_id="user", data_schema=self.add_suggested_values_to_schema(schema, suggested), errors=errors
        )

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Rename a tap."""
        subentry = self._get_reconfigure_subentry()
        if user_input is not None:
            return self.async_update_and_abort(self._get_entry(), subentry, title=user_input[CONF_NAME])
        schema = vol.Schema({vol.Required(CONF_NAME, default=subentry.title): selector.TextSelector()})
        return self.async_show_form(step_id="reconfigure", data_schema=schema)


def _url_error(service: str, value: str) -> str | None:
    try:
        url = URL(value)
    except ValueError:
        return "invalid_url"
    if url.scheme != "https" or not url.host:
        return "invalid_url"
    if service == CONF_BREWFATHER_URL and (url.host != "log.brewfather.net" or not url.query.get("id")):
        return "invalid_brewfather_url"
    return None


class FermenterFlow(ConfigSubentryFlow):
    """Add or change a fermenter."""

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Add a fermenter."""
        return await self._async_form("user", user_input)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Change a fermenter."""
        return await self._async_form("reconfigure", user_input)

    async def _async_form(self, step: str, user_input: dict[str, Any] | None) -> SubentryFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            data = {k: v.strip() if isinstance(v, str) else v for k, v in user_input.items()}
            data = {k: v for k, v in data.items() if v != ""}
            errors = {s: e for s in EXPORT_URLS if s in data and (e := _url_error(s, data[s]))}
            if not errors:
                title = data.pop(CONF_NAME)
                if self.source == SOURCE_RECONFIGURE:
                    return self.async_update_and_abort(
                        self._get_entry(), self._get_reconfigure_subentry(), title=title, data=data
                    )
                return self.async_create_entry(title=title, data=data)
        sensor = selector.EntitySelector(selector.EntitySelectorConfig(domain=["sensor", "input_number"]))
        temperature = selector.EntitySelector(
            selector.EntitySelectorConfig(domain="sensor", device_class="temperature")
        )
        secret = selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))
        schema = vol.Schema(
            {
                vol.Required(CONF_NAME): selector.TextSelector(),
                vol.Required(CONF_GRAVITY): sensor,
                vol.Optional(CONF_TEMPERATURE): temperature,
                vol.Required(CONF_COLOR, default="blue"): selector.SelectSelector(
                    selector.SelectSelectorConfig(options=COLORS, translation_key="color")
                ),
                vol.Required(CONF_TIMEOUT, default=DEFAULT_TIMEOUT): _box(5, 1440, "min"),
                vol.Required(CONF_INTERVAL, default=DEFAULT_INTERVAL): _box(MIN_INTERVAL, 1440, "min"),
                **{vol.Optional(service): secret for service in EXPORT_URLS},
            }
        )
        suggested = user_input
        if suggested is None and self.source == SOURCE_RECONFIGURE:
            subentry = self._get_reconfigure_subentry()
            suggested = {CONF_NAME: subentry.title, **subentry.data}
        return self.async_show_form(
            step_id=step, data_schema=self.add_suggested_values_to_schema(schema, suggested or {}), errors=errors
        )
