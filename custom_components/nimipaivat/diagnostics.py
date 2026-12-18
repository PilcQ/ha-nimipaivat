"""Diagnostics for the Nimipäivät integration."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant

from .coordinator import NimipaivatConfigEntry

TO_REDACT = {CONF_API_KEY}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: NimipaivatConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = entry.runtime_data
    data = coordinator.data
    return {
        "entry": {
            "data": async_redact_data(dict(entry.data), TO_REDACT),
            "options": dict(entry.options),
        },
        "language": coordinator.language,
        "last_update_success": coordinator.last_update_success,
        "last_exception": (
            type(coordinator.last_exception).__name__
            if coordinator.last_exception
            else None
        ),
        "data": (
            {
                "today": asdict(data.today) | {"day": data.today.day.isoformat()},
                "tomorrow": asdict(data.tomorrow)
                | {"day": data.tomorrow.day.isoformat()},
            }
            if data
            else None
        ),
    }
