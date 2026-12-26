from homeassistant.helpers import entity_registry as er

from .conftest import tap


async def _call(hass, domain, service, entity, **data):
    await hass.services.async_call(domain, service, {"entity_id": entity, **data}, blocking=True)


async def test_edit_empty_and_restore(hass, setup, hass_storage):
    entry = await setup(tap(1), tap(2))
    await _call(hass, "text", "set_value", "text.tap_1_beer", value=" Stout ")
    await _call(hass, "number", "set_value", "number.tap_1_original_gravity", value=1.05)
    assert hass.states.get("sensor.tap_1_alcohol").state == "unknown"
    await _call(hass, "number", "set_value", "number.tap_1_final_gravity", value=1.01)
    await _call(hass, "date", "set_value", "date.tap_1_kegged_on", date="2026-12-25")
    await _call(hass, "select", "select_option", "select.tap_1_status", option="on_tap")
    await _call(hass, "select", "select_option", "select.tap_1_glass", option="stout")
    assert hass.states.get("sensor.tap_1_alcohol").state == "5.3"
    assert hass.states.get("text.tap_2_beer").state == ""

    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("text.tap_1_beer").state == "Stout"
    assert hass.states.get("date.tap_1_kegged_on").state == "2026-12-25"

    await _call(hass, "button", "press", "button.tap_1_empty_the_tap")
    assert hass.states.get("text.tap_1_beer").state == ""
    assert hass.states.get("number.tap_1_original_gravity").state == "unknown"
    assert hass.states.get("select.tap_1_status").state == "empty"
    assert hass.states.get("select.tap_1_glass").state == "stout"


async def test_remove_tap(hass, setup):
    entry = await setup(tap(1), tap(2))
    first = next(iter(entry.subentries))
    hass.config_entries.async_remove_subentry(entry, first)
    await hass.async_block_till_done()
    assert hass.states.get("text.tap_1_beer") is None
    assert hass.states.get("text.tap_2_beer") is not None
    assert all(e.config_subentry_id != first for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id))
