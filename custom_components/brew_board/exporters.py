"""Send fermentation readings to brewing services.

URLs hold private keys: never log them, and never raise an error that contains one.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import aiohttp

from .const import CONF_BREWFATHER_URL, CONF_LABAQ_URL

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=20)


class ExportError(Exception):
    """A reading was not accepted. The message is safe to show."""


@dataclass(frozen=True)
class Reading:
    """One corrected reading."""

    name: str
    color: str
    gravity: float
    temperature_c: float | None

    @property
    def temperature_f(self) -> float | None:
        """Temperature in Fahrenheit."""
        return None if self.temperature_c is None else round(self.temperature_c * 9 / 5 + 32, 1)


def build_request(service: str, reading: Reading) -> dict[str, Any]:
    """Return the aiohttp arguments for a service."""
    if service == CONF_BREWFATHER_URL:
        body: dict[str, Any] = {
            "name": reading.name,
            "gravity": reading.gravity,
            "gravity_unit": "G",
            "report_source": "Home Assistant Brew Board",
        }
        if reading.temperature_c is not None:
            body |= {"temp": reading.temperature_c, "temp_unit": "C"}
        return {"json": body}
    # Format of the Tilt app: form fields, Fahrenheit, upper case color
    if reading.temperature_f is None:
        raise ExportError("missing_temperature")
    return {
        "data": {
            "SG": f"{reading.gravity:.3f}",
            "Temp": f"{reading.temperature_f:.1f}",
            "Color": reading.color.upper(),
        }
    }


def check_answer(service: str, body: Any) -> None:
    """Raise when a service answers 200 but refused the reading."""
    if not isinstance(body, dict):
        if service == CONF_BREWFATHER_URL:
            raise ExportError("unexpected_answer")
        return
    result = str(body.get("result", "")).lower()
    if service == CONF_BREWFATHER_URL and result != "ok":
        raise ExportError("refused")
    if result == "error" or (service == CONF_LABAQ_URL and not body.get("row")):
        raise ExportError("refused")


async def async_send(session: aiohttp.ClientSession, service: str, url: str, reading: Reading) -> None:
    """Send one reading, or raise ExportError."""
    request = build_request(service, reading)
    try:
        async with session.post(url, timeout=REQUEST_TIMEOUT, **request) as response:
            if response.status >= 400:
                raise ExportError(f"http_{response.status}")
            try:
                body = await response.json(content_type=None)
            except ValueError:
                body = None
    except (aiohttp.ClientError, TimeoutError):
        raise ExportError("cannot_connect") from None
    check_answer(service, body)
