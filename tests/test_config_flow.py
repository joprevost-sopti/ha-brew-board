from custom_components.brew_board.const import DOMAIN
from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType

from .conftest import fermenter, tap


async def test_user_creates_taps(hass):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"name": "Home Brew", "tap_count": 3})
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    entry = result["result"]
    assert [s.title for s in entry.subentries.values()] == ["Tap 1", "Tap 2", "Tap 3"]
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["reason"] == "single_instance_allowed"


async def test_add_tap(hass, setup):
    entry = await setup(tap(1))
    result = await hass.config_entries.subentries.async_init((entry.entry_id, "tap"), context={"source": SOURCE_USER})
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"number": 1, "name": "x"})
    assert result["errors"] == {"number": "number_used"}
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"number": 2, "name": "Cellar"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert hass.states.get("select.cellar_status").state == "empty"


async def test_fermenter_urls(hass, setup):
    entry = await setup()
    result = await hass.config_entries.subentries.async_init((entry.entry_id, "fermenter"), context={"source": SOURCE_USER})
    base = {"name": "Blue", "gravity_entity": "sensor.sg", "color": "blue", "timeout": 45, "interval": 60}
    bad = {"brewfather_url": "https://example.com/stream?id=1", "labaq_url": "http://labaq.test/x"}
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], base | bad)
    assert result["errors"] == {"brewfather_url": "invalid_brewfather_url", "labaq_url": "invalid_url"}
    good = {"brewfather_url": "https://log.brewfather.net/stream?id=abc"}
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], base | good)
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_reconfigure_fermenter(hass, setup):
    entry = await setup(fermenter(tilt_url="https://example.com/a"))
    sub = next(iter(entry.subentries))
    result = await entry.start_subentry_reconfigure_flow(hass, sub)
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"name": "Green", "gravity_entity": "sensor.sg", "color": "green", "timeout": 30, "interval": 15}
    )
    assert result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert entry.subentries[sub].title == "Green"
    assert "tilt_url" not in entry.subentries[sub].data
