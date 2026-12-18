"""Tests for diagnostics."""

from __future__ import annotations

import json

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.nimipaivat.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .conftest import TEST_KEY


async def test_diagnostics(
    hass: HomeAssistant, setup_integration: MockConfigEntry
) -> None:
    """Test that diagnostics never contain the API key."""
    result = await async_get_config_entry_diagnostics(hass, setup_integration)
    assert result["entry"]["data"]["api_key"] == "**REDACTED**"
    assert TEST_KEY not in json.dumps(result)
    assert result["data"]["today"]["names"]["suomi"][0] == "Niko"
    assert result["last_update_success"] is True
