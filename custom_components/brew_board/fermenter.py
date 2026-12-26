"""Follow one fermenter and export its readings."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigSubentry
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT, STATE_UNAVAILABLE, STATE_UNKNOWN, UnitOfTemperature
from homeassistant.core import CoreState, Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_state_report_event,
    async_track_time_interval,
)
from homeassistant.util import dt as dt_util
from homeassistant.util.unit_conversion import TemperatureConverter

from .brewing import abv
from .const import (
    CONF_COLOR,
    CONF_GRAVITY,
    CONF_INTERVAL,
    CONF_TEMPERATURE,
    CONF_TIMEOUT,
    DEFAULT_INTERVAL,
    DEFAULT_TIMEOUT,
    EXPORT_URLS,
    GRAVITY_MAX,
    GRAVITY_MIN,
    MIN_INTERVAL,
    TICK,
)
from .data import BrewBoardData
from .exporters import ExportError, Reading, async_send

_LOGGER = logging.getLogger(__name__)


def _number(state: State | None) -> float | None:
    if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
        return None
    try:
        return float(state.state)
    except ValueError:
        return None


class Fermenter:
    """Corrected readings of a hydrometer already known to Home Assistant."""

    def __init__(self, hass: HomeAssistant, data: BrewBoardData, subentry: ConfigSubentry) -> None:
        """Initialize."""
        self.hass = hass
        self.data = data
        self.id = subentry.subentry_id
        self.name = subentry.title
        self.config = subentry.data
        self.last_seen: datetime | None = None
        self._unsubscribe: list[Callable[[], None]] = []
        self._exporting = False

    @callback
    def start(self) -> None:
        """Start following the source sensors."""
        source = self.config[CONF_GRAVITY]
        # While Home Assistant starts, a sensor may only have been restored from disk:
        # its age is unknown, so wait for a real reading.
        if self.hass.state is CoreState.running and (state := self.hass.states.get(source)) and _number(state) is not None:
            self.last_seen = state.last_reported
        sources = [source, *([t] if (t := self.config.get(CONF_TEMPERATURE)) else [])]
        self._unsubscribe = [
            async_track_state_change_event(self.hass, sources, self._changed),
            async_track_state_report_event(self.hass, [source], self._reported),
            async_track_time_interval(self.hass, self._tick, TICK),
        ]
        self.data.notify(self.id)

    @callback
    def stop(self) -> None:
        """Stop following."""
        while self._unsubscribe:
            self._unsubscribe.pop()()

    @callback
    def _changed(self, event: Event[EventStateChangedData]) -> None:
        new = event.data["new_state"]
        if (
            event.data["entity_id"] == self.config[CONF_GRAVITY]
            and event.data["old_state"] is not None  # None: just added, maybe restored
            and _number(new) is not None
        ):
            self.last_seen = dt_util.utcnow()
        self.data.notify(self.id)

    @callback
    def _reported(self, event: Event[Any]) -> None:
        if _number(event.data["new_state"]) is not None:
            self.last_seen = dt_util.utcnow()

    @property
    def active(self) -> bool:
        """Whether the hydrometer was heard recently."""
        limit = timedelta(minutes=self.config.get(CONF_TIMEOUT, DEFAULT_TIMEOUT))
        return self.last_seen is not None and dt_util.utcnow() - self.last_seen < limit

    @property
    def gravity(self) -> float | None:
        """Corrected specific gravity."""
        raw = _number(self.hass.states.get(self.config[CONF_GRAVITY]))
        if raw is None:
            return None
        value = round(raw + self.data.get(self.id, "correction"), 4)
        return value if GRAVITY_MIN <= value <= GRAVITY_MAX else None

    @property
    def temperature(self) -> float | None:
        """Temperature in Celsius."""
        if not (source := self.config.get(CONF_TEMPERATURE)):
            return None
        state = self.hass.states.get(source)
        if (value := _number(state)) is None:
            return None
        unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT, UnitOfTemperature.CELSIUS)
        if unit not in TemperatureConverter.VALID_UNITS:
            return None
        return round(TemperatureConverter.convert(value, unit, UnitOfTemperature.CELSIUS), 1)

    @property
    def abv(self) -> float | None:
        """Estimated alcohol so far."""
        return abv(self.data.get(self.id, "original_gravity"), self.gravity)

    @property
    def services(self) -> list[str]:
        """Export services that are set up."""
        return [service for service in EXPORT_URLS if self.config.get(service)]

    async def _tick(self, now: datetime) -> None:
        self.data.notify(self.id)
        await self.async_export(now)

    async def async_export(self, now: datetime) -> None:
        """Send a reading to every service that is due."""
        if self._exporting or not self.active or (gravity := self.gravity) is None:
            return
        self._exporting = True
        try:
            interval = timedelta(minutes=max(MIN_INTERVAL, self.config.get(CONF_INTERVAL, DEFAULT_INTERVAL)))
            reading = Reading(self.name, self.config.get(CONF_COLOR, self.name), gravity, self.temperature)
            session = async_get_clientsession(self.hass)
            for service in self.services:
                previous = self.data.get(self.id, "exports").get(service, {})
                tried = dt_util.parse_datetime(previous.get("tried", ""))
                if tried and now - tried < interval - timedelta(seconds=5):
                    continue
                result = {**previous, "tried": now.isoformat(), "error": None}
                try:
                    await async_send(session, service, self.config[service], reading)
                    result["sent"] = now.isoformat()
                except ExportError as err:
                    result["error"] = str(err)
                    if previous.get("error") != str(err):
                        _LOGGER.warning("%s: reading not accepted by %s (%s)", self.name, service.removesuffix("_url"), err)
                self.data.update(self.id, exports={**self.data.get(self.id, "exports"), service: result})
        finally:
            self._exporting = False
