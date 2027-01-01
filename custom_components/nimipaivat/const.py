"""Constants for the Nimipäivät integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "nimipaivat"

CONF_NAME_DAY_TYPES: Final = "name_day_types"

API_BASE_URL: Final = "https://nimipaivarajapinta.fi"
API_TIMEOUT: Final = 15
API_PER_PAGE: Final = 100

UPDATE_INTERVAL: Final = timedelta(hours=6)
# After a failed update, try again sooner, so a missed midnight update does not
# leave the sensors unavailable for hours. About 5 requests per try, well under
# the API's 100 requests an hour.
RETRY_INTERVAL: Final = timedelta(minutes=15)
# A whole update never takes longer than this, even if the API stalls.
UPDATE_TIMEOUT: Final = 45

ATTRIBUTION: Final = (
    "Calendar and name day data provided by the University of Helsinki Almanac Office"
)

# Name day calendars offered by the API, in display order.
NAME_DAY_TYPES: Final = (
    "suomi",
    "ruotsi",
    "saame",
    "ortod",
    "historiallinen",
    "koira",
    "kissa",
    "hevonen",
)
DEFAULT_NAME_DAY_TYPES: Final = ["suomi"]

CARD_URL: Final = "/nimipaivat/nimipaiva-card.js"
