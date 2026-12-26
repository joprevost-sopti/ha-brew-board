"""Button that empties a tap."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import BrewBoardConfigEntry
from .const import SUBENTRY_TAP
from .entity import TapEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: BrewBoardConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Set up the buttons."""
    for subentry in entry.get_subentries_of_type(SUBENTRY_TAP):
        async_add_entities([EmptyButton(entry, subentry, "empty")], config_subentry_id=subentry.subentry_id)


class EmptyButton(TapEntity, ButtonEntity):
    """Empty the tap."""

    async def async_press(self) -> None:
        """Erase everything known about the beer."""
        self._data.clear_tap(self._item)
