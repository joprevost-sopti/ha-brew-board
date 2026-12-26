"""Whether a hydrometer is heard."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import BrewBoardConfigEntry
from .const import SUBENTRY_FERMENTER
from .entity import FermenterEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: BrewBoardConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Set up the binary sensors."""
    for subentry in entry.get_subentries_of_type(SUBENTRY_FERMENTER):
        async_add_entities([ActiveSensor(entry, subentry, "active")], config_subentry_id=subentry.subentry_id)


class ActiveSensor(FermenterEntity, BinarySensorEntity):
    """On while readings arrive."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    @property
    def is_on(self) -> bool:
        """Return whether a reading arrived recently."""
        return self._fermenter.active
