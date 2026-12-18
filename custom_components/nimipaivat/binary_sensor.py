"""Flag day and holiday binary sensors."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import DayInfo
from .coordinator import NimipaivatConfigEntry, NimipaivatCoordinator
from .entity import NimipaivatEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class NimipaivatBinarySensorDescription(BinarySensorEntityDescription):
    """Describe a calendar binary sensor."""

    name_fn: Callable[[DayInfo], str | None]
    attrs_fn: Callable[[DayInfo], dict[str, Any]] = lambda day: {}


BINARY_SENSORS: tuple[NimipaivatBinarySensorDescription, ...] = (
    NimipaivatBinarySensorDescription(
        key="flag_day",
        icon="mdi:flag",
        name_fn=lambda day: day.flag_day,
        attrs_fn=lambda day: {"flags": list(day.flags)},
    ),
    NimipaivatBinarySensorDescription(
        key="holiday",
        icon="mdi:party-popper",
        name_fn=lambda day: day.holiday,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NimipaivatConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        NimipaivatBinarySensor(coordinator, description)
        for description in BINARY_SENSORS
    )


class NimipaivatBinarySensor(NimipaivatEntity, BinarySensorEntity):
    """On when today is a flag day or a holiday."""

    entity_description: NimipaivatBinarySensorDescription

    def __init__(
        self,
        coordinator: NimipaivatCoordinator,
        description: NimipaivatBinarySensorDescription,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool:
        """Return true when today is such a day."""
        return self.entity_description.name_fn(self.coordinator.data.today) is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the name of the day."""
        today = self.coordinator.data.today
        return {
            "day_name": self.entity_description.name_fn(today),
            **self.entity_description.attrs_fn(today),
        }
