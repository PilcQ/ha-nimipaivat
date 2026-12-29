"""Fixtures for Nimipäivät tests."""

from __future__ import annotations

import asyncio
import importlib
import json
from pathlib import Path
import re
from typing import Any

from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
    AiohttpClientMockResponse,
)

from custom_components.nimipaivat.const import API_BASE_URL, CONF_NAME_DAY_TYPES, DOMAIN

FIXTURES = Path(__file__).parent / "fixtures"
TEST_KEY = "ndt_test_key_0000"
TODAY_URL = f"{API_BASE_URL}/api/namedays/today"
SEARCH_URL = re.compile(
    re.escape(API_BASE_URL) + r"/api/typesense/collections/(\w+)/documents/search"
)
EMPTY_SEARCH: dict[str, Any] = {"found": 0, "hits": [], "out_of": 100, "page": 1}


def load_fixture(name: str) -> dict[str, Any]:
    """Load a JSON fixture."""
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Enable custom integrations."""


@pytest.fixture(autouse=True)
def frozen_today(freezer) -> None:
    """Run every test on Independence Day, 6 December 2026, at noon in Helsinki."""
    freezer.move_to("2026-12-06 10:00:00+00:00")


@pytest.fixture(autouse=True)
async def helsinki_time_zone(hass: HomeAssistant) -> None:
    """Use the Finnish time zone."""
    await hass.config.async_set_time_zone("Europe/Helsinki")


async def search_side_effect(method, url, data):
    """Answer searches with saved responses of 6 and 7 December 2026."""
    collection = SEARCH_URL.search(str(url)).group(1)
    filter_by = (data or {}).get("filter_by", "")
    if collection == "namedays":
        payload = (
            load_fixture("namedays_2026-12-07.json")
            if filter_by.startswith("day:=7 && month:=12")
            else EMPTY_SEARCH
        )
    elif "2026-12-06" in filter_by:
        payload = load_fixture(f"{collection}.json")
    else:
        payload = EMPTY_SEARCH
    return AiohttpClientMockResponse(method, url, json=payload)


@pytest.fixture
def mock_api(aioclient_mock: AiohttpClientMocker) -> AiohttpClientMocker:
    """Mock the name day API with saved responses."""
    aioclient_mock.get(TODAY_URL, json=load_fixture("today_2026-12-06.json"))
    aioclient_mock.post(SEARCH_URL, side_effect=search_side_effect)
    return aioclient_mock


@pytest.fixture
def config_entry() -> MockConfigEntry:
    """Return a config entry."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="Nimipäivät",
        data={CONF_API_KEY: TEST_KEY},
        options={CONF_NAME_DAY_TYPES: ["suomi", "ruotsi"]},
    )


@pytest.fixture
async def setup_integration(
    hass: HomeAssistant, config_entry: MockConfigEntry, mock_api: AiohttpClientMocker
) -> MockConfigEntry:
    """Set up the integration."""
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    return config_entry


# Every parser, where it is used. Add new ones here.
PARSERS = ("custom_components.nimipaivat.api.json_loads",)


@pytest.fixture(autouse=True)
def no_parsing_in_event_loop(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail when a parser runs in the event loop."""
    for target in PARSERS:
        monkeypatch.setattr(target, _off_loop(target, _resolve(target)))


def _resolve(target: str) -> Any:
    module, name = target.rsplit(".", 1)
    return getattr(importlib.import_module(module), name)


def _off_loop(target: str, func: Any) -> Any:
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return func(*args, **kwargs)
        raise AssertionError(f"{target} ran in the event loop")

    return wrapper
