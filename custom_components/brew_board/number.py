"""Numbers of taps and fermenters."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberEntityDescription, NumberMode
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import BrewBoardConfigEntry
from .const import SUBENTRY_FERMENTER, SUBENTRY_TAP
from .entity import BrewBoardEntity, FermenterEntity, TapEntity


def _gravity(key: str) -> NumberEntityDescription:
    return NumberEntityDescription(key=key, native_min_value=0.98, native_max_value=1.2, native_step=0.001)


TAP_NUMBERS = (
    _gravity("original_gravity"),
    _gravity("final_gravity"),
    NumberEntityDescription(key="ibu", native_min_value=0, native_max_value=200, native_step=1),
    NumberEntityDescription(key="srm", native_min_value=0, native_max_value=80, native_step=0.1),
)
FERMENTER_NUMBERS = (
    _gravity("original_gravity"),
    NumberEntityDescription(
        key="correction",
        native_min_value=-0.05,
        native_max_value=0.05,
        native_step=0.001,
        entity_category=EntityCategory.CONFIG,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: BrewBoardConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Set up the numbers."""
    for kind, cls, descriptions in (
        (SUBENTRY_TAP, TapNumber, TAP_NUMBERS),
        (SUBENTRY_FERMENTER, FermenterNumber, FERMENTER_NUMBERS),
    ):
        for subentry in entry.get_subentries_of_type(kind):
            async_add_entities(
                [cls(entry, subentry, description) for description in descriptions],
                config_subentry_id=subentry.subentry_id,
            )


class _Number(BrewBoardEntity, NumberEntity):
    """A stored number."""

    _attr_mode = NumberMode.BOX

    def __init__(self, entry, subentry, description: NumberEntityDescription) -> None:
        """Initialize."""
        super().__init__(entry, subentry, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> float | None:
        """Return the number."""
        return self._value

    async def async_set_native_value(self, value: float) -> None:
        """Change the number."""
        self._data.update(self._item, **{self._key: round(value, 4)})


class TapNumber(_Number, TapEntity):
    """A number of a tap."""


class FermenterNumber(_Number, FermenterEntity):
    """A number of a fermenter."""
