import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import AuthError, HomeHubClient, HomeHubError
from .const import DOMAIN

SCHEMA = vol.Schema({vol.Required("code"): str})


def parse_code(code):
    """Split "https://site#hh_key" into (address, key)."""
    url, _, key = code.strip().rpartition("#")
    url = url.rstrip("/")
    if url.startswith(("http://", "https://")) and key.startswith("hh_"):
        return url, key
    return None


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

    async def _connect(self, user_input):
        """Return (url, key, data, error) for a pasted connection code."""
        parsed = parse_code(user_input["code"])
        if not parsed:
            return None, None, None, "invalid_code"
        data, error = await self._check(*parsed)
        return *parsed, data, error

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            url, key, data, error = await self._connect(user_input)
            if error:
                errors["base"] = error
            else:
                await self.async_set_unique_id(f"{url}#{data['home']['id']}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=data["home"]["name"], data={"url": url, "api_key": key})
        return self.async_show_form(step_id="user", errors=errors, data_schema=SCHEMA)

    async def _replace(self, step_id, entry, user_input):
        """Swap in a new code (new key or new site address) for the same home."""
        errors = {}
        if user_input is not None:
            url, key, data, error = await self._connect(user_input)
            if not error and str(data["home"]["id"]) != entry.unique_id.rpartition("#")[2]:
                error = "wrong_home"
            if error:
                errors["base"] = error
            else:
                return self.async_update_reload_and_abort(
                    entry, unique_id=f"{url}#{data['home']['id']}", data_updates={"url": url, "api_key": key})
        return self.async_show_form(step_id=step_id, errors=errors, data_schema=SCHEMA)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._replace("reauth_confirm", self._get_reauth_entry(), user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self._replace("reconfigure", self._get_reconfigure_entry(), user_input)
