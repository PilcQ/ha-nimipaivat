"""Tests for the automation blueprints."""

from __future__ import annotations

from pathlib import Path

from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.automation.config import AUTOMATION_BLUEPRINT_SCHEMA
from homeassistant.components.blueprint.models import Blueprint
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util import yaml as yaml_util
import pytest
from pytest_homeassistant_custom_component.common import (
    async_fire_time_changed,
    async_mock_service,
)

BLUEPRINTS = Path(__file__).parent.parent / "blueprints" / "automation" / "nimipaivat"
DEVICE_ACTION = """  - domain: mobile_app
    type: notify
    device_id: !input notify_device"""
TODAY = "sensor.nimipaivat_name_days_today"
TOMORROW = "sensor.nimipaivat_name_days_tomorrow"
FLAG = "binary_sensor.nimipaivat_flag_day_today"


@pytest.mark.parametrize(
    "path", sorted(BLUEPRINTS.glob("*.yaml")), ids=lambda p: p.name
)
def test_blueprint_is_valid(path: Path) -> None:
    """Test that each blueprint passes Home Assistant's schema."""
    blueprint = Blueprint(
        yaml_util.load_yaml(path),
        expected_domain="automation",
        schema=AUTOMATION_BLUEPRINT_SCHEMA,
    )
    assert blueprint.domain == "automation"
    assert DEVICE_ACTION in path.read_text(encoding="utf-8")


async def _setup(
    hass: HomeAssistant, name: str, inputs: dict, states: dict[str, tuple[str, dict]]
) -> list:
    """Install a blueprint with a test action instead of the phone notification."""
    text = (BLUEPRINTS / name).read_text(encoding="utf-8")
    head, actions = text.split("\nactions:\n")
    actions = actions.replace(DEVICE_ACTION, "  - action: test.notify\n    data:")
    actions = actions.replace("\n    title:", "\n      title:").replace(
        "\n    message:", "\n      message:"
    )
    text = f"{head}\nactions:\n{actions}"
    target = Path(hass.config.path("blueprints/automation/nimipaivat"))
    await hass.async_add_executor_job(lambda: target.mkdir(parents=True, exist_ok=True))
    await hass.async_add_executor_job((target / name).write_text, text, "utf-8")
    for entity_id, (state, attributes) in states.items():
        hass.states.async_set(entity_id, state, attributes)
    calls = async_mock_service(hass, "test", "notify")
    assert await async_setup_component(
        hass,
        "automation",
        {
            "automation": {
                "use_blueprint": {
                    "path": f"nimipaivat/{name}",
                    "input": {"notify_device": "abc123", **inputs},
                }
            }
        },
    )
    await hass.async_block_till_done()
    return calls


async def _stop(hass: HomeAssistant) -> None:
    """Turn the automations off, so no time trigger is left armed after the test."""
    await hass.services.async_call(
        "automation", "turn_off", {"entity_id": "all"}, blocking=True
    )
    await hass.async_block_till_done()


async def _fire(hass: HomeAssistant, freezer: FrozenDateTimeFactory, at: str) -> None:
    freezer.move_to(at)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


DAY_STATES = {
    TODAY: (
        "Niko, Nils, Nikke",
        {
            "names": ["Niko", "Nils", "Nikke"],
            "suomi": ["Niko"],
            "ruotsi": ["Nils"],
            "koira": ["Nikke"],
        },
    ),
    TOMORROW: (
        "Sampsa, Agata",
        {
            "names": ["Sampsa", "Agata"],
            "suomi": ["Sampsa"],
            "ruotsi": ["Agata"],
            "koira": [],
        },
    ),
}


async def test_daily_name_days(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Test the daily notification with chosen calendars and tomorrow."""
    calls = await _setup(
        hass,
        "daily_name_days.yaml",
        {
            "today_sensor": TODAY,
            "tomorrow_sensor": TOMORROW,
            "include_tomorrow": True,
            "calendars": ["suomi", "koira"],
            "notify_time": "07:30:00",
        },
        DAY_STATES,
    )
    await _fire(hass, freezer, "2026-12-07 05:30:00+00:00")  # 07:30 in Helsinki
    assert len(calls) == 1
    assert calls[0].data["title"] == "Nimipäivät"
    assert calls[0].data["message"] == "Tänään: Niko, Nikke\nHuomenna: Sampsa"
    await _stop(hass)


async def test_daily_name_days_skips_empty_day(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Test that nothing is sent when the chosen calendars have no names."""
    calls = await _setup(
        hass,
        "daily_name_days.yaml",
        {"today_sensor": TODAY, "calendars": ["hevonen"], "notify_time": "07:30:00"},
        DAY_STATES,
    )
    await _fire(hass, freezer, "2026-12-07 05:30:00+00:00")
    assert calls == []
    await _stop(hass)


async def test_name_day_reminder(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Test the reminder for listed names, ignoring case and spaces."""
    calls = await _setup(
        hass,
        "name_day_reminder.yaml",
        {
            "names": " niko ,Agata, Jukka",
            "today_sensor": TODAY,
            "tomorrow_sensor": TOMORROW,
            "notify_time": "08:00:00",
        },
        DAY_STATES,
    )
    await _fire(hass, freezer, "2026-12-07 06:00:00+00:00")
    assert len(calls) == 1
    assert calls[0].data["message"] == (
        "Tänään on nimipäivä: Niko\nHuomenna on nimipäivä: Agata"
    )
    await _stop(hass)


async def test_name_day_reminder_day_before_only(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Test that only tomorrow is checked when chosen."""
    calls = await _setup(
        hass,
        "name_day_reminder.yaml",
        {
            "names": "Niko",
            "today_sensor": TODAY,
            "tomorrow_sensor": TOMORROW,
            "when": "tomorrow",
            "notify_time": "08:00:00",
        },
        DAY_STATES,
    )
    await _fire(hass, freezer, "2026-12-07 06:00:00+00:00")
    assert calls == []
    await _stop(hass)


async def test_flag_day(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """Test the flag day reminder."""
    calls = await _setup(
        hass,
        "flag_day.yaml",
        {"flag_day_sensor": FLAG, "notify_time": "07:00:00"},
        {FLAG: ("on", {"day_name": "Itsenäisyyspäivä", "flags": ["fi"]})},
    )
    await _fire(hass, freezer, "2026-12-07 05:00:00+00:00")
    assert len(calls) == 1
    assert calls[0].data["message"] == "Tänään liputetaan: Itsenäisyyspäivä"

    hass.states.async_set(FLAG, "off", {"day_name": None})
    await _fire(hass, freezer, "2026-12-08 05:00:00+00:00")
    assert len(calls) == 1
    await _stop(hass)
