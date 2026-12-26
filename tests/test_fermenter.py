from datetime import timedelta
import json

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.brew_board.diagnostics import async_get_config_entry_diagnostics
from homeassistant.core import CoreState
from homeassistant.util import dt as dt_util

from .conftest import fermenter

BF = "https://log.brewfather.net/stream?id=SECRETKEY"
LABAQ = "https://labaq.test/tilt/SECRETKEY/exec"
TILT = "https://sheet.test/SECRETKEY/exec"


async def _wait(hass, freezer, **delta):
    freezer.tick(timedelta(**delta))
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done(wait_background_tasks=True)


async def _set(hass, entity, value):
    await hass.services.async_call("number", "set_value", {"entity_id": entity, "value": value}, blocking=True)


def _source(hass, sg="1.013", temp="59", unit="°F"):
    hass.states.async_set("sensor.sg", sg)
    hass.states.async_set("sensor.temp", temp, {"unit_of_measurement": unit})


async def test_values_and_timeout(hass, setup, freezer: FrozenDateTimeFactory):
    _source(hass)
    await setup(fermenter())
    await _set(hass, "number.blue_gravity_correction", -0.011)
    await _set(hass, "number.blue_original_gravity", 1.05)
    assert hass.states.get("sensor.blue_gravity").state == "1.002"
    assert hass.states.get("sensor.blue_temperature").state == "15.0"
    assert hass.states.get("sensor.blue_alcohol").state == "6.3"
    assert hass.states.get("binary_sensor.blue_active").state == "on"

    await _wait(hass, freezer, minutes=40)
    hass.states.async_set("sensor.sg", "1.013")  # same value reported again
    await _wait(hass, freezer, minutes=40)
    assert hass.states.get("binary_sensor.blue_active").state == "on"
    await _wait(hass, freezer, minutes=6)
    assert hass.states.get("binary_sensor.blue_active").state == "off"


@pytest.mark.parametrize("bad", ["unavailable", "unknown", "abc", "1013"])
async def test_bad_gravity(hass, setup, bad):
    _source(hass, sg=bad)
    await setup(fermenter())
    assert hass.states.get("sensor.blue_gravity").state == "unknown"


async def test_active_right_after_setup(hass, setup):
    _source(hass)
    await setup(fermenter())
    assert hass.states.get("binary_sensor.blue_active").state == "on"


async def test_restored_state_is_not_a_reading(hass, setup, freezer, aioclient_mock):
    aioclient_mock.post(TILT, text="ok")
    hass.set_state(CoreState.starting)
    _source(hass)
    await setup(fermenter(tilt_url=TILT))
    await _wait(hass, freezer, minutes=2)
    assert hass.states.get("binary_sensor.blue_active").state == "off"
    assert aioclient_mock.call_count == 0
    hass.states.async_set("sensor.sg", "1.012")
    await _wait(hass, freezer, minutes=2)
    assert hass.states.get("binary_sensor.blue_active").state == "on"
    assert aioclient_mock.call_count == 1


async def test_exports(hass, setup, freezer, aioclient_mock, caplog):
    aioclient_mock.post(BF, json={"result": "OK"})
    aioclient_mock.post(LABAQ, json={"result": "success", "row": 1})
    aioclient_mock.post(TILT, text="<html>ok</html>")
    _source(hass)
    entry = await setup(fermenter(brewfather_url=BF, labaq_url=LABAQ, tilt_url=TILT))
    await _wait(hass, freezer, minutes=1)
    assert aioclient_mock.call_count == 3
    sent = {str(c[1]): c[2] for c in aioclient_mock.mock_calls}
    assert sent[BF]["gravity"] == 1.013 and sent[BF]["temp"] == 15.0 and sent[BF]["name"] == "Blue"
    assert sent[LABAQ] == {"SG": "1.013", "Temp": "59.0", "Color": "BLUE"} == sent[TILT]
    for name in ("brewfather", "labaq", "the_other_address"):
        assert hass.states.get(f"sensor.blue_last_sent_to_{name}").state not in ("unknown", "unavailable")

    for _ in range(30):
        await _wait(hass, freezer, minutes=1)
        hass.states.async_set("sensor.sg", "1.013")
    assert aioclient_mock.call_count == 3  # interval respected
    assert await hass.config_entries.async_reload(entry.entry_id)
    await _wait(hass, freezer, minutes=1)
    assert aioclient_mock.call_count == 3  # also across a reload
    for _ in range(30):
        hass.states.async_set("sensor.sg", "1.013")
        await _wait(hass, freezer, minutes=1)
    assert aioclient_mock.call_count == 6
    assert "SECRETKEY" not in json.dumps(await async_get_config_entry_diagnostics(hass, entry))


@pytest.mark.parametrize(
    ("answer", "error"),
    [
        ({"json": {"result": "success", "row": 0}}, "refused"),
        ({"json": {"result": "error"}}, "refused"),
        ({"status": 404}, "http_404"),
        ({"exc": TimeoutError()}, "cannot_connect"),
    ],
)
async def test_export_errors(hass, setup, freezer, aioclient_mock, caplog, answer, error):
    aioclient_mock.post(LABAQ, **answer)
    _source(hass)
    await setup(fermenter(labaq_url=LABAQ))
    await _wait(hass, freezer, minutes=1)
    state = hass.states.get("sensor.blue_last_sent_to_labaq")
    assert state.state == "unknown"
    assert state.attributes["error"] == error
    assert "not accepted by labaq" in caplog.text
    assert not [r for r in caplog.records if r.name.startswith("custom_components.brew_board") and "SECRETKEY" in r.getMessage()]
