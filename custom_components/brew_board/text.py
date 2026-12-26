"""Text fields of a tap."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import BrewBoardConfigEntry
from .const import SUBENTRY_TAP
from .entity import TapEntity

KEYS = ("beer_name", "style", "malts", "hops")


async def async_setup_entry(
    hass: HomeAssistant, entry: BrewBoardConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Set up the text fields."""
    for subentry in entry.get_subentries_of_type(SUBENTRY_TAP):
        async_add_entities([TapText(entry, subentry, key) for key in KEYS], config_subentry_id=subentry.subentry_id)


class TapText(TapEntity, TextEntity):
    """A text field."""

    _attr_native_max = 255

    @property
    def native_value(self) -> str:
        """Return the text."""
        return self._value

    async def async_set_value(self, value: str) -> None:
        """Change the text."""
        self._data.update(self._item, **{self._key: value.strip()})
