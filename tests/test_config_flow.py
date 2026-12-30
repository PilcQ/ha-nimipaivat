"""Tests for the config flow."""

from __future__ import annotations

from homeassistant.config_entries import SOURCE_REAUTH, SOURCE_USER, ConfigEntryState
from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.nimipaivat.const import CONF_NAME_DAY_TYPES, DOMAIN

from .conftest import (
    SEARCH_URL,
    TEST_KEY,
    TODAY_URL,
    load_fixture,
    search_side_effect,
)


async def test_user_flow(hass: HomeAssistant, mock_api: AiohttpClientMocker) -> None:
    """Test a successful setup."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: f"  {TEST_KEY} ", CONF_NAME_DAY_TYPES: ["suomi", "saame"]},
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {CONF_API_KEY: TEST_KEY}
    assert result["options"] == {CONF_NAME_DAY_TYPES: ["suomi", "saame"]}
    _, _, _, headers = mock_api.mock_calls[0]
    assert headers["Authorization"] == f"Bearer {TEST_KEY}"


@pytest.mark.parametrize(
    ("status", "exc", "error"),
    [
        (401, None, "invalid_auth"),
        (500, None, "cannot_connect"),
        (200, TimeoutError(), "cannot_connect"),
        (200, RuntimeError("boom"), "unknown"),
    ],
)
async def test_user_flow_errors(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    status: int,
    exc: Exception | None,
    error: str,
) -> None:
    """Test errors, and that the flow recovers."""
    aioclient_mock.get(TODAY_URL, status=status, exc=exc, json={})
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: TEST_KEY, CONF_NAME_DAY_TYPES: ["suomi"]},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": error}

    aioclient_mock.clear_requests()
    aioclient_mock.get(TODAY_URL, json={"success": True})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: TEST_KEY, CONF_NAME_DAY_TYPES: ["suomi"]},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_user_flow_requires_a_calendar(
    hass: HomeAssistant, mock_api: AiohttpClientMocker
) -> None:
    """Test that at least one calendar must be chosen."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_API_KEY: TEST_KEY, CONF_NAME_DAY_TYPES: []}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_NAME_DAY_TYPES: "no_types"}


async def test_single_instance(
    hass: HomeAssistant, config_entry: MockConfigEntry
) -> None:
    """Test that only one entry is allowed."""
    config_entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_reconfigure(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test changing the API key keeps the entities."""
    entity_ids_before = set(hass.states.async_entity_ids())
    result = await setup_integration.start_reconfigure_flow(hass)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reconfigure"

    calls = aioclient_mock.call_count
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_API_KEY: "ndt_new_key"}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert setup_integration.data[CONF_API_KEY] == "ndt_new_key"
    assert aioclient_mock.call_count > calls + 1  # validated and reloaded
    assert set(hass.states.async_entity_ids()) == entity_ids_before


async def test_reconfigure_invalid_key(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test a rejected key during reconfigure."""
    result = await setup_integration.start_reconfigure_flow(hass)
    aioclient_mock.clear_requests()
    aioclient_mock.get(TODAY_URL, status=401)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_API_KEY: "ndt_bad"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "invalid_auth"}
    assert setup_integration.data[CONF_API_KEY] == TEST_KEY


async def test_reauth(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    mock_api: AiohttpClientMocker,
) -> None:
    """Test reauthentication."""
    result = await setup_integration.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_API_KEY: "ndt_fresh"}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert setup_integration.data[CONF_API_KEY] == "ndt_fresh"


async def _setup_with_rejected_key(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Start with an entry whose setup failed because the key was rejected."""
    aioclient_mock.get(TODAY_URL, status=401)
    config_entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.state is ConfigEntryState.SETUP_ERROR

    # The new key works.
    aioclient_mock.clear_requests()
    aioclient_mock.get(TODAY_URL, json=load_fixture("today_2026-12-06.json"))
    aioclient_mock.post(SEARCH_URL, side_effect=search_side_effect)


async def test_reauth_after_failed_setup(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test a new key recovers an entry whose setup failed, without a restart."""
    await _setup_with_rejected_key(hass, config_entry, aioclient_mock)
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert len(flows) == 1
    assert flows[0]["context"]["source"] == SOURCE_REAUTH

    result = await hass.config_entries.flow.async_configure(
        flows[0]["flow_id"], {CONF_API_KEY: "ndt_fresh"}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert config_entry.data[CONF_API_KEY] == "ndt_fresh"
    assert config_entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.nimipaivat_name_days_today") is not None


async def test_reconfigure_after_failed_setup(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test reconfigure also recovers an entry whose setup failed."""
    await _setup_with_rejected_key(hass, config_entry, aioclient_mock)
    result = await config_entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_API_KEY: "ndt_new_key"}
    )
    await hass.async_block_till_done()
    assert result["reason"] == "reconfigure_successful"
    assert config_entry.state is ConfigEntryState.LOADED


async def test_options(hass: HomeAssistant, setup_integration: MockConfigEntry) -> None:
    """Test changing the calendars."""
    result = await hass.config_entries.options.async_init(setup_integration.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_NAME_DAY_TYPES: []}
    )
    assert result["errors"] == {CONF_NAME_DAY_TYPES: "no_types"}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_NAME_DAY_TYPES: ["ruotsi"]}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert setup_integration.options == {CONF_NAME_DAY_TYPES: ["ruotsi"]}
    assert hass.states.get("sensor.nimipaivat_name_days_today").state == (
        "Nils, Niklas, Nico, Nicole, Nicolas, Nicolina"
    )
