"""Tests for the sensors and binary sensors."""

from __future__ import annotations

import asyncio
from datetime import timedelta

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
    AiohttpClientMockResponse,
)

from custom_components.nimipaivat.const import (
    ATTRIBUTION,
    RETRY_INTERVAL,
    UPDATE_INTERVAL,
)

from .conftest import (
    EMPTY_SEARCH,
    SEARCH_URL,
    TODAY_URL,
    load_fixture,
    search_side_effect,
)

TODAY = "sensor.nimipaivat_name_days_today"
TOMORROW = "sensor.nimipaivat_name_days_tomorrow"
FLAG = "binary_sensor.nimipaivat_flag_day_today"
HOLIDAY = "binary_sensor.nimipaivat_holiday_today"
TODAY_FI = ["Niko", "Niilo", "Niklas", "Niki", "Niila", "Nikolas", "Nikolai"]
TODAY_SV = ["Nils", "Niklas", "Nico", "Nicole", "Nicolas", "Nicolina"]


async def test_sensors(hass: HomeAssistant, setup_integration: MockConfigEntry) -> None:
    """Test the states and attributes on Independence Day."""
    today = hass.states.get(TODAY)
    expected = TODAY_FI + [name for name in TODAY_SV if name not in TODAY_FI]
    assert today.state == ", ".join(expected)
    assert today.attributes["date"] == "2026-12-06"
    assert today.attributes["names"] == expected
    assert today.attributes["suomi"] == TODAY_FI
    assert today.attributes["ruotsi"] == TODAY_SV
    assert "saame" not in today.attributes
    assert today.attributes["flag_day"] == "Itsenäisyyspäivä"
    assert today.attributes["holiday"] == "Itsenäisyyspäivä"
    assert today.attributes["attribution"] == ATTRIBUTION

    tomorrow = hass.states.get(TOMORROW)
    # Search results come in random order; numeric ids give the almanac order.
    assert tomorrow.state == "Sampsa, Agata, Agda, Ågot"
    assert tomorrow.attributes["date"] == "2026-12-07"
    assert tomorrow.attributes["flag_day"] is None

    flag = hass.states.get(FLAG)
    assert flag.state == STATE_ON
    assert flag.attributes["day_name"] == "Itsenäisyyspäivä"
    assert flag.attributes["flags"] == ["fi"]
    holiday = hass.states.get(HOLIDAY)
    assert holiday.state == STATE_ON
    assert holiday.attributes["day_name"] == "Itsenäisyyspäivä"


async def test_calendars_in_almanac_order(
    hass: HomeAssistant,
    mock_api: AiohttpClientMocker,
) -> None:
    """Test that names follow the calendar order, not the order they were ticked."""
    entry = MockConfigEntry(
        domain="nimipaivat",
        data={"api_key": "ndt_test"},
        options={"name_day_types": ["kissa", "ruotsi", "suomi"]},
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    today = hass.states.get(TODAY)
    assert today.state.startswith("Niko, Niilo")
    assert today.state.endswith("Nikke, Nisse")
    assert list(today.attributes)[2:5] == ["suomi", "ruotsi", "kissa"]


async def test_swedish_names(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    mock_api: AiohttpClientMocker,
) -> None:
    """Test that a Swedish Home Assistant gets Swedish day names."""
    hass.config.language = "sv"
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(FLAG).attributes["day_name"] == "Självständighetsdagen"


async def test_no_names(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test a date without names gives an unknown state."""
    aioclient_mock.get(
        TODAY_URL,
        json={"success": True, "date": {"day": 6, "month": 12, "year": 2026}},
    )
    aioclient_mock.post(SEARCH_URL, json=EMPTY_SEARCH)
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(TODAY).state == STATE_UNKNOWN
    assert hass.states.get(TODAY).attributes["names"] == []
    assert hass.states.get(FLAG).state == STATE_OFF
    assert hass.states.get(HOLIDAY).state == STATE_OFF


async def test_server_on_other_date(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test that today's names are searched when the server's date differs."""
    today = load_fixture("today_2026-12-06.json")
    today["date"] = {"day": 5, "month": 12, "year": 2026}  # server still on UTC
    aioclient_mock.get(TODAY_URL, json=today)

    async def search(method, url, data):
        filter_by = data["filter_by"]
        hits = []
        if filter_by.startswith("day:=6 && month:=12"):
            hits = [{"document": {"id": "1", "name": "Haettu", "type": "suomi"}}]
        return AiohttpClientMockResponse(
            method, url, json={"found": len(hits), "hits": hits}
        )

    aioclient_mock.post(SEARCH_URL, side_effect=search)
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(TODAY).state == "Haettu"


async def test_long_state_is_truncated(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test that a long list fits in the state."""
    names = [{"name": f"Nimi{i:03}", "type": "suomi"} for i in range(60)]
    aioclient_mock.get(
        TODAY_URL,
        json={
            "date": {"day": 6, "month": 12, "year": 2026},
            "name_days_by_type": {"suomi": names},
        },
    )
    aioclient_mock.post(SEARCH_URL, json=EMPTY_SEARCH)
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    state = hass.states.get(TODAY)
    assert len(state.state) <= 255
    assert state.state.endswith("…")
    assert len(state.attributes["names"]) == 60


async def test_pagination(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test that every page of a search is read."""

    async def pages(method, url, data):
        if not data["filter_by"].startswith("day:="):
            return AiohttpClientMockResponse(method, url, json=EMPTY_SEARCH)
        page = data["page"]
        hits = [
            {
                "document": {
                    "id": str(page * 1000 + i),
                    "name": f"P{page}-{i}",
                    "type": "suomi",
                }
            }
            for i in range(100 if page == 1 else 5)
        ]
        return AiohttpClientMockResponse(
            method, url, json={"found": 105, "out_of": 9000, "hits": hits}
        )

    aioclient_mock.get(TODAY_URL, json=load_fixture("today_2026-12-06.json"))
    aioclient_mock.post(SEARCH_URL, side_effect=pages)
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert len(hass.states.get(TOMORROW).attributes["names"]) == 105


async def test_update_failure_makes_entities_unavailable(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Test that an API error gives unavailable entities."""
    aioclient_mock.clear_requests()
    aioclient_mock.get(TODAY_URL, status=500)
    aioclient_mock.post(SEARCH_URL, status=500)
    freezer.tick(UPDATE_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert hass.states.get(TODAY).state == STATE_UNAVAILABLE
    assert hass.states.get(FLAG).state == STATE_UNAVAILABLE


async def test_html_response_is_an_error(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test that the website's HTML instead of JSON is handled as an error."""
    aioclient_mock.get(TODAY_URL, text="<!DOCTYPE html><html></html>")
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    assert config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_setup_retry_on_error(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test that setup is retried when the API is down."""
    aioclient_mock.get(TODAY_URL, status=503)
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    assert config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_auth_failure_starts_reauth(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test that a rejected key starts reauthentication."""
    aioclient_mock.get(TODAY_URL, status=401)
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    assert config_entry.state is ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress()
    assert [flow["context"]["source"] for flow in flows] == ["reauth"]


async def test_midnight_refresh(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Test that the data is refreshed when the day changes."""
    calls = aioclient_mock.call_count
    freezer.move_to("2026-12-06 22:00:11+00:00")  # 00:00:11 in Helsinki
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert aioclient_mock.call_count > calls
    today = hass.states.get(TODAY)
    assert today.attributes["date"] == "2026-12-07"
    assert today.state == "Sampsa, Agata, Agda, Ågot"
    assert hass.states.get(FLAG).state == STATE_OFF


async def test_unload(hass: HomeAssistant, setup_integration: MockConfigEntry) -> None:
    """Test unloading the entry."""
    assert await hass.config_entries.async_unload(setup_integration.entry_id)
    assert setup_integration.state is ConfigEntryState.NOT_LOADED


async def test_failed_update_retries_sooner(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Test a failed update is retried in 15 minutes, not in 6 hours."""
    coordinator = setup_integration.runtime_data
    assert coordinator.update_interval == UPDATE_INTERVAL
    aioclient_mock.clear_requests()
    aioclient_mock.get(TODAY_URL, status=503)
    aioclient_mock.post(SEARCH_URL, status=503)
    freezer.tick(UPDATE_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert hass.states.get(TODAY).state == STATE_UNAVAILABLE
    assert coordinator.update_interval == RETRY_INTERVAL

    # The API is back: the retry recovers and the normal interval returns.
    aioclient_mock.clear_requests()
    aioclient_mock.get(TODAY_URL, json=load_fixture("today_2026-12-06.json"))
    aioclient_mock.post(SEARCH_URL, side_effect=search_side_effect)
    freezer.tick(RETRY_INTERVAL + timedelta(seconds=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert hass.states.get(TODAY).state != STATE_UNAVAILABLE
    assert coordinator.update_interval == UPDATE_INTERVAL


async def test_stalled_api_does_not_hang_setup(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    monkeypatch: pytest.MonkeyPatch,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Test that an API that never answers ends in a retry, not a hang."""

    async def stall(method, url, data):
        # Time is frozen in the tests: move it on until the timeout hits.
        while True:
            freezer.tick(1)
            await asyncio.sleep(0)

    monkeypatch.setattr("custom_components.nimipaivat.coordinator.UPDATE_TIMEOUT", 5)
    aioclient_mock.get(TODAY_URL, side_effect=stall)
    aioclient_mock.post(SEARCH_URL, side_effect=stall)
    config_entry.add_to_hass(hass)
    async with asyncio.timeout(60):  # fails the test instead of hanging it
        await hass.config_entries.async_setup(config_entry.entry_id)
    assert config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_requests_run_at_the_same_time(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
) -> None:
    """Test that one refresh sends its requests in parallel, not one by one."""
    running = 0
    most = 0

    async def counted(answer):
        nonlocal running, most
        running += 1
        most = max(most, running)
        for _ in range(10):  # let the other requests start
            await asyncio.sleep(0)
        running -= 1
        return await answer

    async def today(method, url, data):
        return await counted(
            asyncio.sleep(
                0,
                AiohttpClientMockResponse(
                    method, url, json=load_fixture("today_2026-12-06.json")
                ),
            )
        )

    async def search(method, url, data):
        return await counted(search_side_effect(method, url, data))

    aioclient_mock.get(TODAY_URL, side_effect=today)
    aioclient_mock.post(SEARCH_URL, side_effect=search)
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    # today + 3 calendar collections + tomorrow's names
    assert aioclient_mock.call_count == 5
    assert most == 5
