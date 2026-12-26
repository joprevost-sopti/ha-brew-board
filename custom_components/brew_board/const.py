"""Constants for Brew Board."""

from datetime import timedelta
from typing import Final

DOMAIN: Final = "brew_board"

SUBENTRY_TAP: Final = "tap"
SUBENTRY_FERMENTER: Final = "fermenter"

CONF_TAP_COUNT: Final = "tap_count"
CONF_NUMBER: Final = "number"
CONF_GRAVITY: Final = "gravity_entity"
CONF_TEMPERATURE: Final = "temperature_entity"
CONF_COLOR: Final = "color"
CONF_TIMEOUT: Final = "timeout"
CONF_INTERVAL: Final = "interval"
CONF_BREWFATHER_URL: Final = "brewfather_url"
CONF_LABAQ_URL: Final = "labaq_url"
CONF_TILT_URL: Final = "tilt_url"
EXPORT_URLS: Final = (CONF_BREWFATHER_URL, CONF_LABAQ_URL, CONF_TILT_URL)

MAX_TAPS: Final = 24
MIN_INTERVAL: Final = 15  # minutes, Brewfather ignores anything faster
DEFAULT_INTERVAL: Final = 60
DEFAULT_TIMEOUT: Final = 45
TICK: Final = timedelta(minutes=1)

STATUS_ON_TAP: Final = "on_tap"
STATUS_PLANNED: Final = "planned"
STATUS_EMPTY: Final = "empty"
STATUSES: Final = [STATUS_ON_TAP, STATUS_PLANNED, STATUS_EMPTY]
GLASSES: Final = ["blonde", "white", "ipa", "stout", "brown", "fruit"]
COLORS: Final = ["red", "green", "black", "purple", "orange", "blue", "yellow", "pink"]

GRAVITY_MIN: Final = 0.98
GRAVITY_MAX: Final = 1.2
