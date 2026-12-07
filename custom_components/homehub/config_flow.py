import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import AuthError, HomeHubClient, HomeHubError
from .const import DOMAIN


class HomeHubConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def _check(self, url, key):
        """Return (data, error)."""
        try:
            return await HomeHubClient(async_get_clientsession(self.hass), url, key).home(), None
        except AuthError:
            return None, "invalid_auth"
        except HomeHubError:
            return None, "cannot_connect"

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            url = user_input["url"].strip().rstrip("/")
            key = user_input["api_key"].strip()
            data, error = await self._check(url, key)
            if error:
                errors["base"] = error
            else:
                await self.async_set_unique_id(f"{url}#{data['home']['id']}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=data["home"]["name"], data={"url": url, "api_key": key})
        schema = vol.Schema({vol.Required("url"): str, vol.Required("api_key"): str})
        return self.async_show_form(
            step_id="user", errors=errors,
            data_schema=self.add_suggested_values_to_schema(schema, user_input or {}))

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        errors = {}
        entry = self._get_reauth_entry()
        if user_input is not None:
            key = user_input["api_key"].strip()
            data, error = await self._check(entry.data["url"], key)
            if not error and f"{entry.data['url']}#{data['home']['id']}" != entry.unique_id:
                error = "wrong_home"
            if error:
                errors["base"] = error
            else:
                return self.async_update_reload_and_abort(entry, data_updates={"api_key": key})
        return self.async_show_form(
            step_id="reauth_confirm", errors=errors, data_schema=vol.Schema({vol.Required("api_key"): str}))
