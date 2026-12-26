"""Diagnostics, without the private export addresses."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from . import BrewBoardConfigEntry
from .const import EXPORT_URLS


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: BrewBoardConfigEntry) -> dict[str, Any]:
    """Return diagnostics."""
    return {
        "subentries": [
            {"type": s.subentry_type, "title": s.title, "data": async_redact_data(dict(s.data), EXPORT_URLS)}
            for s in entry.subentries.values()
        ],
        "active": {f.name: f.active for f in entry.runtime_data.fermenters.values()},
    }
