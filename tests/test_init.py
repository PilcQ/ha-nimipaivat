"""Tests for setup and the bundled card."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from custom_components.nimipaivat.const import CARD_URL


async def test_card_is_served(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    hass_client: ClientSessionGenerator,
) -> None:
    """Test that the dashboard card is registered and served."""
    client = await hass_client()
    response = await client.get(CARD_URL)
    assert response.status == 200
    assert "nimipaiva-card" in await response.text()
