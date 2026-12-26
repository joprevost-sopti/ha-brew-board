"""Kegging date of a tap."""

from __future__ import annotations

from datetime import date

from homeassistant.components.date import DateEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import BrewBoardConfigEntry
from .const import SUBENTRY_TAP
from .data import parse_date
from .entity import TapEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: BrewBoardConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Set up the dates."""
    for subentry in entry.get_subentries_of_type(SUBENTRY_TAP):
        async_add_entities([TapDate(entry, subentry, "kegged")], config_subentry_id=subentry.subentry_id)


class TapDate(TapEntity, DateEntity):
    """Kegging date."""

    @property
    def native_value(self) -> date | None:
        """Return the date."""
        return parse_date(self._value)

    async def async_set_value(self, value: date) -> None:
        """Change the date."""
        self._data.update(self._item, **{self._key: value.isoformat()})
