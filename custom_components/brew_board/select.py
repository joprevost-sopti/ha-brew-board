"""Choices of a tap."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import BrewBoardConfigEntry
from .const import GLASSES, STATUSES, SUBENTRY_TAP
from .entity import TapEntity

OPTIONS = {"status": STATUSES, "glass": GLASSES}


async def async_setup_entry(
    hass: HomeAssistant, entry: BrewBoardConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Set up the choices."""
    for subentry in entry.get_subentries_of_type(SUBENTRY_TAP):
        async_add_entities([TapSelect(entry, subentry, key) for key in OPTIONS], config_subentry_id=subentry.subentry_id)


class TapSelect(TapEntity, SelectEntity):
    """A choice."""

    @property
    def options(self) -> list[str]:
        """Return the possible choices."""
        return OPTIONS[self._key]

    @property
    def current_option(self) -> str | None:
        """Return the choice."""
        return self._value

    async def async_select_option(self, option: str) -> None:
        """Change the choice."""
        self._data.update(self._item, **{self._key: option})
