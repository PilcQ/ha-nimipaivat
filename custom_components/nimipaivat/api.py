"""Client for the University of Helsinki Almanac Office name day API."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable
from dataclasses import dataclass, field
from datetime import date
from typing import Any

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.util.json import json_loads

from .const import API_BASE_URL, API_PER_PAGE, API_TIMEOUT

TODAY_PATH = "/api/namedays/today"
SEARCH_PATH = "/api/typesense/collections/{collection}/documents/search"
MAX_PAGES = 10


class NimipaivatError(Exception):
    """Base error for the name day API."""


class NimipaivatAuthError(NimipaivatError):
    """The API key was rejected."""


class NimipaivatConnectionError(NimipaivatError):
    """The API could not be reached or returned an error."""


@dataclass(slots=True)
class DayInfo:
    """Name days and calendar information for one date."""

    day: date
    names: dict[str, list[str]] = field(default_factory=dict)
    holiday: str | None = None
    flag_day: str | None = None
    flags: list[str] = field(default_factory=list)
    notable_day: str | None = None

    def names_for(self, types: list[str]) -> list[str]:
        """Return the names of the given calendars, in the given order."""
        result: list[str] = []
        for name_type in types:
            for name in self.names.get(name_type, []):
                if name not in result:
                    result.append(name)
        return result


class NimipaivatApi:
    """Small async client for the name day API."""

    def __init__(
        self, hass: HomeAssistant, session: aiohttp.ClientSession, api_key: str
    ) -> None:
        """Initialize the client."""
        self._hass = hass
        self._session = session
        self._api_key = api_key

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make a request and return the decoded JSON body."""
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Accept": "application/json",
        }
        try:
            async with asyncio.timeout(API_TIMEOUT):
                response = await self._session.request(
                    method,
                    f"{API_BASE_URL}{path}",
                    params=params,
                    json=json,
                    headers=headers,
                )
                if response.status in (401, 403):
                    raise NimipaivatAuthError(f"API key rejected ({response.status})")
                if response.status >= 400:
                    raise NimipaivatConnectionError(
                        f"API returned HTTP {response.status}"
                    )
                raw = await response.read()
            # Parsed outside the event loop.
            data = (
                await self._hass.async_add_executor_job(json_loads, raw)
                if raw.strip()
                else None
            )
        except NimipaivatError:
            raise
        except TimeoutError as err:
            raise NimipaivatConnectionError("Timeout while contacting the API") from err
        except (aiohttp.ClientError, ValueError) as err:
            raise NimipaivatConnectionError(
                f"Error while contacting the API: {type(err).__name__}"
            ) from err
        if not isinstance(data, dict):
            raise NimipaivatConnectionError("Unexpected response from the API")
        return data

    async def async_validate(self) -> None:
        """Check that the API key works."""
        await self._request("GET", TODAY_PATH)

    async def async_get_today(
        self, types: list[str]
    ) -> tuple[date, dict[str, list[str]]] | None:
        """Return the server's date and its names, in almanac order."""
        data = await self._request("GET", TODAY_PATH)
        server_date = data.get("date") or {}
        try:
            day = date(
                int(server_date["year"]),
                int(server_date["month"]),
                int(server_date["day"]),
            )
        except (KeyError, TypeError, ValueError):
            return None
        names: dict[str, list[str]] = {}
        by_type = data.get("name_days_by_type")
        if not isinstance(by_type, dict):
            by_type = {}
            for item in data.get("name_days") or []:
                by_type.setdefault(item.get("type"), []).append(item)
        for name_type in types:
            for item in by_type.get(name_type) or []:
                if isinstance(item, dict) and item.get("name"):
                    names.setdefault(name_type, []).append(str(item["name"]))
        return day, names

    async def async_get_name_days(
        self, day: date, types: list[str]
    ) -> dict[str, list[str]]:
        """Search the names of one date, grouped by calendar type."""
        filter_by = f"day:={day.day} && month:={day.month}"
        if types:
            filter_by += f" && type:[{','.join(types)}]"
        documents = await self._search("namedays", filter_by)
        # The search does not keep the almanac order; the numeric ids follow it.
        documents.sort(key=_id_sort_key)
        names: dict[str, list[str]] = {}
        for document in documents:
            name = document.get("name")
            name_type = document.get("type")
            if name and name_type:
                names.setdefault(name_type, []).append(str(name))
        return names

    async def _search(self, collection: str, filter_by: str) -> list[dict[str, Any]]:
        """Return every document of a collection that matches a filter."""
        documents: list[dict[str, Any]] = []
        page = 1
        while True:
            data = await self._request(
                "POST",
                SEARCH_PATH.format(collection=collection),
                json={
                    "q": "*",
                    "filter_by": filter_by,
                    "per_page": API_PER_PAGE,
                    "page": page,
                },
            )
            hits = data.get("hits") or []
            documents.extend(
                hit["document"]
                for hit in hits
                if isinstance(hit, dict) and isinstance(hit.get("document"), dict)
            )
            found = data.get("found")
            if (
                not hits
                or not isinstance(found, int)
                or page * API_PER_PAGE >= found
                or page >= MAX_PAGES
            ):
                break
            page += 1
        return documents

    async def async_get_calendar(
        self, days: list[date]
    ) -> dict[date, dict[str, dict[str, Any]]]:
        """Return holidays, flag days and notable days of the given dates."""
        dates = f"date:[{','.join(day.isoformat() for day in days)}]"
        sources = (
            ("holiday", "holidays", " && in_short_list:=true"),
            ("flag_day", "flag_days", ""),
            ("notable_day", "notable_days", ""),
        )
        # The three searches run at the same time.
        found = await _gather(
            *(
                self._search(collection, dates + extra)
                for _, collection, extra in sources
            )
        )
        result: dict[date, dict[str, dict[str, Any]]] = {}
        for (key, _, _), documents in zip(sources, found, strict=True):
            for document in documents:
                try:
                    item_date = date.fromisoformat(document["date"])
                except (KeyError, TypeError, ValueError):
                    continue
                result.setdefault(item_date, {}).setdefault(key, document)
        return result

    async def async_get_days(
        self, days: list[date], types: list[str], lang: str
    ) -> list[DayInfo]:
        """Return name days and calendar information for the given dates."""
        # Every request runs at the same time, so a refresh takes about as long
        # as the slowest one. The first day usually comes from the today
        # endpoint; the others need a search.
        today, calendar, *later = await _gather(
            self.async_get_today(types),
            self.async_get_calendar(days),
            *(self.async_get_name_days(day, types) for day in days[1:]),
        )
        searched = dict(zip(days[1:], later, strict=True))
        result: list[DayInfo] = []
        for day in days:
            if today is not None and today[0] == day:
                names = today[1]
            elif day in searched:
                names = searched[day]
            else:
                names = await self.async_get_name_days(day, types)
            info = DayInfo(day=day, names=names)
            items = calendar.get(day, {})
            info.holiday = _name_of(items.get("holiday"), lang)
            flag_day = items.get("flag_day")
            info.flag_day = _name_of(flag_day, lang)
            if flag_day:
                info.flags = list(flag_day.get("flags") or [])
            info.notable_day = _name_of(items.get("notable_day"), lang)
            result.append(info)
        return result


async def _gather(*aws: Awaitable[Any]) -> list[Any]:
    """Run requests at the same time and wait for all of them.

    Every request finishes (each has its own timeout) before an error is
    raised, so none is left running. A rejected key wins over other errors.
    """
    results = await asyncio.gather(*aws, return_exceptions=True)
    errors = [r for r in results if isinstance(r, BaseException)]
    for error in errors:
        if isinstance(error, NimipaivatAuthError):
            raise error
    if errors:
        raise errors[0]
    return results


def _id_sort_key(document: dict[str, Any]) -> tuple[int, int, str]:
    """Sort numeric ids first, in numeric order."""
    value = str(document.get("id", ""))
    return (0, int(value), "") if value.isdigit() else (1, 0, value)


def _name_of(item: dict[str, Any] | None, lang: str) -> str | None:
    """Return the name of a calendar item in the given language."""
    if not item:
        return None
    name = item.get(f"name_{lang}") or item.get("name_fi") or item.get("name_sv")
    return str(name) if name else None
