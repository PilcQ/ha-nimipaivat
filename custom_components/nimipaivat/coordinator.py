"""Data update coordinator for the Nimipäivät integration."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import DayInfo, NimipaivatApi, NimipaivatAuthError, NimipaivatError
from .const import (
    CONF_NAME_DAY_TYPES,
    DEFAULT_NAME_DAY_TYPES,
    DOMAIN,
    NAME_DAY_TYPES,
    RETRY_INTERVAL,
    UPDATE_INTERVAL,
    UPDATE_TIMEOUT,
)

_LOGGER = logging.getLogger(__name__)

type NimipaivatConfigEntry = ConfigEntry[NimipaivatCoordinator]


@dataclass(slots=True)
class NimipaivatData:
    """Data for today and tomorrow."""

    today: DayInfo
    tomorrow: DayInfo


class NimipaivatCoordinator(DataUpdateCoordinator[NimipaivatData]):
    """Fetch today's and tomorrow's name days."""

    config_entry: NimipaivatConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: NimipaivatConfigEntry, api: NimipaivatApi
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.api = api

    @property
    def name_day_types(self) -> list[str]:
        """Return the selected calendars in almanac order, not in click order."""
        selected = set(
            self.config_entry.options.get(CONF_NAME_DAY_TYPES, DEFAULT_NAME_DAY_TYPES)
        )
        return [name_type for name_type in NAME_DAY_TYPES if name_type in selected]

    @property
    def language(self) -> str:
        """Return the API language that matches Home Assistant."""
        return "sv" if (self.hass.config.language or "").startswith("sv") else "fi"

    async def _async_update_data(self) -> NimipaivatData:
        """Fetch data from the API."""
        today = dt_util.now().date()
        days = [today, today + timedelta(days=1)]
        # Retry sooner until an update succeeds.
        self.update_interval = RETRY_INTERVAL
        try:
            async with asyncio.timeout(UPDATE_TIMEOUT):
                today_info, tomorrow_info = await self.api.async_get_days(
                    days, self.name_day_types, self.language
                )
        except NimipaivatAuthError as err:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN, translation_key="invalid_auth"
            ) from err
        except (NimipaivatError, TimeoutError) as err:
            error = "timeout" if isinstance(err, TimeoutError) else str(err)
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="update_failed",
                translation_placeholders={"error": error},
            ) from err
        self.update_interval = UPDATE_INTERVAL
        return NimipaivatData(today=today_info, tomorrow=tomorrow_info)
