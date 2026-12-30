"""Config flow for the Nimipäivät integration."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

from homeassistant.config_entries import (
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_API_KEY
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
import voluptuous as vol

from .api import NimipaivatApi, NimipaivatAuthError, NimipaivatError
from .const import CONF_NAME_DAY_TYPES, DEFAULT_NAME_DAY_TYPES, DOMAIN, NAME_DAY_TYPES
from .coordinator import NimipaivatConfigEntry

_LOGGER = logging.getLogger(__name__)

API_KEY_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))
TYPES_SELECTOR = SelectSelector(
    SelectSelectorConfig(
        options=list(NAME_DAY_TYPES),
        multiple=True,
        mode=SelectSelectorMode.LIST,
        translation_key=CONF_NAME_DAY_TYPES,
    )
)


class NimipaivatConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Nimipäivät."""

    VERSION = 1

    async def _async_validate_key(self, api_key: str) -> str | None:
        """Return an error key, or None when the API key works."""
        api = NimipaivatApi(self.hass, async_get_clientsession(self.hass), api_key)
        try:
            await api.async_validate()
        except NimipaivatAuthError:
            return "invalid_auth"
        except NimipaivatError:
            return "cannot_connect"
        except Exception:
            _LOGGER.exception("Unexpected error while validating the API key")
            return "unknown"
        return None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the API key and the calendars."""
        errors: dict[str, str] = {}
        if user_input is not None:
            api_key = user_input[CONF_API_KEY].strip()
            types = user_input.get(CONF_NAME_DAY_TYPES) or []
            if not types:
                errors[CONF_NAME_DAY_TYPES] = "no_types"
            elif error := await self._async_validate_key(api_key):
                errors["base"] = error
            else:
                return self.async_create_entry(
                    title="Nimipäivät",
                    data={CONF_API_KEY: api_key},
                    options={CONF_NAME_DAY_TYPES: types},
                )
        schema = vol.Schema(
            {
                vol.Required(CONF_API_KEY): API_KEY_SELECTOR,
                vol.Required(
                    CONF_NAME_DAY_TYPES, default=DEFAULT_NAME_DAY_TYPES
                ): TYPES_SELECTOR,
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )

    async def _async_step_new_key(
        self,
        step_id: str,
        entry: NimipaivatConfigEntry,
        user_input: dict[str, Any] | None,
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            api_key = user_input[CONF_API_KEY].strip()
            if error := await self._async_validate_key(api_key):
                errors["base"] = error
            else:
                # Reload explicitly: after a failed setup there is no
                # update listener to do it.
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_API_KEY: api_key}
                )
        return self.async_show_form(
            step_id=step_id,
            data_schema=vol.Schema({vol.Required(CONF_API_KEY): API_KEY_SELECTOR}),
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Start reauthentication when the API key stops working."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for a new API key."""
        return await self._async_step_new_key(
            "reauth_confirm", self._get_reauth_entry(), user_input
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change the API key."""
        return await self._async_step_new_key(
            "reconfigure", self._get_reconfigure_entry(), user_input
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: NimipaivatConfigEntry) -> OptionsFlow:
        """Return the options flow."""
        return NimipaivatOptionsFlow()


class NimipaivatOptionsFlow(OptionsFlowWithReload):
    """Choose which calendars are shown; the entry reloads when they change."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if not user_input.get(CONF_NAME_DAY_TYPES):
                errors[CONF_NAME_DAY_TYPES] = "no_types"
            else:
                return self.async_create_entry(data=user_input)
        current = self.config_entry.options.get(
            CONF_NAME_DAY_TYPES, DEFAULT_NAME_DAY_TYPES
        )
        schema = vol.Schema(
            {vol.Required(CONF_NAME_DAY_TYPES, default=list(current)): TYPES_SELECTOR}
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
