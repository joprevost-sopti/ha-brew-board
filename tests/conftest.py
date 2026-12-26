"""Fixtures."""

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.brew_board.const import DOMAIN


@pytest.fixture(autouse=True)
def _custom_integrations(enable_custom_integrations):
    """Allow the integration to load."""


def tap(n):
    return {"subentry_type": "tap", "title": f"Tap {n}", "data": {"number": n}, "unique_id": f"tap_{n}"}


def fermenter(**data):
    base = {"gravity_entity": "sensor.sg", "temperature_entity": "sensor.temp", "color": "blue", "timeout": 45, "interval": 60}
    return {"subentry_type": "fermenter", "title": "Blue", "data": base | data, "unique_id": None}


@pytest.fixture
def setup(hass):
    """Set up the integration with subentries."""

    async def _setup(*subentries):
        entry = MockConfigEntry(domain=DOMAIN, title="Home Brew", data={}, subentries_data=list(subentries))
        entry.add_to_hass(hass)
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        return entry

    return _setup
