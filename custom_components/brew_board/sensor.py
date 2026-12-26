"""Calculated values."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from . import BrewBoardConfigEntry
from .brewing import abv
from .const import CONF_TEMPERATURE, EXPORT_URLS, SUBENTRY_FERMENTER, SUBENTRY_TAP
from .entity import BrewBoardEntity, FermenterEntity, TapEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: BrewBoardConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Set up the sensors."""
    for subentry in entry.get_subentries_of_type(SUBENTRY_TAP):
        async_add_entities([TapAbv(entry, subentry, "abv")], config_subentry_id=subentry.subentry_id)
    for subentry in entry.get_subentries_of_type(SUBENTRY_FERMENTER):
        entities: list[SensorEntity] = [
            GravitySensor(entry, subentry, "gravity"),
            FermenterAbv(entry, subentry, "abv"),
            *(ExportSensor(entry, subentry, service) for service in EXPORT_URLS if subentry.data.get(service)),
        ]
        if subentry.data.get(CONF_TEMPERATURE):
            entities.append(TemperatureSensor(entry, subentry, "temperature"))
        async_add_entities(entities, config_subentry_id=subentry.subentry_id)


class _Abv(BrewBoardEntity, SensorEntity):
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_suggested_display_precision = 1


class TapAbv(_Abv, TapEntity):
    """Alcohol of the beer on tap."""

    @property
    def native_value(self) -> float | None:
        """Return the alcohol."""
        return abv(self._data.get(self._item, "original_gravity"), self._data.get(self._item, "final_gravity"))


class FermenterAbv(_Abv, FermenterEntity):
    """Alcohol made so far."""

    _attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> float | None:
        """Return the alcohol."""
        return self._fermenter.abv


class GravitySensor(FermenterEntity, SensorEntity):
    """Corrected gravity."""

    _attr_native_unit_of_measurement = "SG"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 3

    @property
    def native_value(self) -> float | None:
        """Return the gravity."""
        return self._fermenter.gravity


class TemperatureSensor(FermenterEntity, SensorEntity):
    """Temperature of the beer."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> float | None:
        """Return the temperature."""
        return self._fermenter.temperature


class ExportSensor(FermenterEntity, SensorEntity):
    """Last reading accepted by a service."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def _export(self) -> dict[str, Any]:
        return self._data.get(self._item, "exports").get(self._key, {})

    @property
    def native_value(self) -> datetime | None:
        """Return when a reading was last accepted."""
        return dt_util.parse_datetime(self._export.get("sent") or "")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the last error."""
        return {"error": self._export.get("error")}
