"""Persistent beer data. Entities read from and write to this single source."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store

from .const import DOMAIN, GLASSES, STATUS_EMPTY

SAVE_DELAY = 2


def empty_tap() -> dict[str, Any]:
    """Return the values of an empty tap."""
    return {
        "beer_name": "",
        "style": "",
        "malts": "",
        "hops": "",
        "original_gravity": None,
        "final_gravity": None,
        "ibu": None,
        "srm": None,
        "kegged": None,
        "status": STATUS_EMPTY,
        "glass": GLASSES[0],
    }


def empty_fermenter() -> dict[str, Any]:
    """Return the values of a new fermenter."""
    return {"correction": 0.0, "original_gravity": None, "exports": {}}


class BrewBoardData:
    """Values of every tap and fermenter, keyed by subentry id."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize."""
        self._store: Store[dict[str, dict[str, Any]]] = Store(hass, 1, DOMAIN)
        self._items: dict[str, dict[str, Any]] = {}
        self._listeners: dict[str, list[Callable[[], None]]] = {}

    async def async_load(self, taps: list[str], fermenters: list[str]) -> None:
        """Load saved values and forget removed items."""
        saved = await self._store.async_load() or {}
        self._items = {
            **{i: {**empty_tap(), **saved.get(i, {})} for i in taps},
            **{i: {**empty_fermenter(), **saved.get(i, {})} for i in fermenters},
        }
        if set(saved) - set(self._items):
            self._save()

    async def async_flush(self) -> None:
        """Write pending changes now."""
        await self._store.async_save(self._items)

    @callback
    def _save(self) -> None:
        self._store.async_delay_save(lambda: self._items, SAVE_DELAY)

    def get(self, item_id: str, key: str) -> Any:
        """Return one value."""
        return self._items[item_id][key]

    @callback
    def update(self, item_id: str, **values: Any) -> None:
        """Change values, save them and refresh the entities of that item."""
        if values:
            self._items[item_id].update(values)
            self._save()
        self.notify(item_id)

    @callback
    def notify(self, item_id: str) -> None:
        """Refresh the entities of an item."""
        for listener in list(self._listeners.get(item_id, [])):
            listener()

    @callback
    def clear_tap(self, item_id: str) -> None:
        """Empty a tap but keep its glass, which often matches the real one."""
        self.update(item_id, **{**empty_tap(), "glass": self.get(item_id, "glass")})

    @callback
    def listen(self, item_id: str, listener: Callable[[], None]) -> Callable[[], None]:
        """Call listener whenever the item changes. Returns the unsubscribe function."""
        self._listeners.setdefault(item_id, []).append(listener)
        return lambda: self._listeners[item_id].remove(listener)


def parse_date(value: str | None) -> date | None:
    """Return a stored ISO date."""
    return date.fromisoformat(value) if value else None
