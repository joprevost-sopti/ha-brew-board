"""Base entities."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigSubentry
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import Entity

from . import BrewBoardConfigEntry
from .const import DOMAIN
from .fermenter import Fermenter


class BrewBoardEntity(Entity):
    """Entity of a tap or a fermenter."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _model: str

    def __init__(self, entry: BrewBoardConfigEntry, subentry: ConfigSubentry, key: str) -> None:
        """Initialize."""
        self._data = entry.runtime_data.data
        self._item = subentry.subentry_id
        self._key = key
        self._attr_translation_key = key
        self._attr_unique_id = f"{subentry.subentry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, subentry.subentry_id)},
            name=subentry.title,
            manufacturer="Brew Board",
            model=self._model,
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        """Follow the changes of the item."""
        self.async_on_remove(self._data.listen(self._item, self.async_write_ha_state))

    @property
    def _value(self) -> Any:
        return self._data.get(self._item, self._key)


class TapEntity(BrewBoardEntity):
    """Entity of a tap."""

    _model = "Tap"


class FermenterEntity(BrewBoardEntity):
    """Entity of a fermenter."""

    _model = "Fermenter"

    def __init__(self, entry: BrewBoardConfigEntry, subentry: ConfigSubentry, key: str) -> None:
        """Initialize."""
        super().__init__(entry, subentry, key)
        self._fermenter: Fermenter = entry.runtime_data.fermenters[subentry.subentry_id]
