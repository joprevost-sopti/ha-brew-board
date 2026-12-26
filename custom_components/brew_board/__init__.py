"""Brew Board: what is on tap and what is fermenting."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import DOMAIN, SUBENTRY_FERMENTER, SUBENTRY_TAP
from .data import BrewBoardData
from .fermenter import Fermenter

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
CARD = "brew-board-card.js"

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.DATE,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.TEXT,
]


@dataclass
class BrewBoardRuntime:
    """Objects shared by the platforms."""

    data: BrewBoardData
    fermenters: dict[str, Fermenter]


type BrewBoardConfigEntry = ConfigEntry[BrewBoardRuntime]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the card to the browsers."""
    integration = await async_get_integration(hass, DOMAIN)
    url = f"/{DOMAIN}/{CARD}"
    await hass.http.async_register_static_paths([StaticPathConfig(url, str(Path(__file__).parent / "frontend" / CARD), True)])
    add_extra_js_url(hass, f"{url}?v={integration.version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: BrewBoardConfigEntry) -> bool:
    """Set up Brew Board."""
    taps = [i for i, s in entry.subentries.items() if s.subentry_type == SUBENTRY_TAP]
    fermenters = {i: s for i, s in entry.subentries.items() if s.subentry_type == SUBENTRY_FERMENTER}
    data = BrewBoardData(hass)
    await data.async_load(taps, list(fermenters))
    entry.runtime_data = BrewBoardRuntime(data, {i: Fermenter(hass, data, s) for i, s in fermenters.items()})
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    for fermenter in entry.runtime_data.fermenters.values():
        fermenter.start()
        entry.async_on_unload(fermenter.stop)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: BrewBoardConfigEntry) -> bool:
    """Unload Brew Board."""
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.data.async_flush()
    return unloaded


async def _async_reload(hass: HomeAssistant, entry: BrewBoardConfigEntry) -> None:
    """Reload after a tap or a fermenter was added, changed or removed."""
    await hass.config_entries.async_reload(entry.entry_id)
