"""Name day sensors."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import DayInfo
from .coordinator import NimipaivatConfigEntry, NimipaivatCoordinator, NimipaivatData
from .entity import NimipaivatEntity

PARALLEL_UPDATES = 0
MAX_STATE_LENGTH = 255


@dataclass(frozen=True, kw_only=True)
class NimipaivatSensorDescription(SensorEntityDescription):
    """Describe a name day sensor."""

    day_fn: Callable[[NimipaivatData], DayInfo]


SENSORS: tuple[NimipaivatSensorDescription, ...] = (
    NimipaivatSensorDescription(
        key="today",
        icon="mdi:cake-variant",
        day_fn=lambda data: data.today,
    ),
    NimipaivatSensorDescription(
        key="tomorrow",
        icon="mdi:cake-variant-outline",
        day_fn=lambda data: data.tomorrow,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NimipaivatConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        NimipaivatSensor(coordinator, description) for description in SENSORS
    )


def _join(names: list[str]) -> str:
    """Join names into a state that fits Home Assistant's 255 character limit."""
    text = ", ".join(names)
    if len(text) <= MAX_STATE_LENGTH:
        return text
    return text[: MAX_STATE_LENGTH - 1].rsplit(", ", 1)[0] + "…"


class NimipaivatSensor(NimipaivatEntity, SensorEntity):
    """Names celebrating their name day on a date."""

    entity_description: NimipaivatSensorDescription

    def __init__(
        self,
        coordinator: NimipaivatCoordinator,
        description: NimipaivatSensorDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def _day(self) -> DayInfo:
        return self.entity_description.day_fn(self.coordinator.data)

    @property
    def native_value(self) -> str | None:
        """Return the names as a comma separated list."""
        names = self._day.names_for(self.coordinator.name_day_types)
        return _join(names) if names else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the names per calendar and other details of the date."""
        day = self._day
        types = self.coordinator.name_day_types
        attributes: dict[str, Any] = {
            "date": day.day.isoformat(),
            "names": day.names_for(types),
        }
        for name_type in types:
            attributes[name_type] = list(day.names.get(name_type, []))
        attributes["holiday"] = day.holiday
        attributes["flag_day"] = day.flag_day
        attributes["notable_day"] = day.notable_day
        return attributes
