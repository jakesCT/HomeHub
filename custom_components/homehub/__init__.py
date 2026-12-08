"""HomeHub: home maintenance from your own HomeHub site."""
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import HomeHubClient
from .coordinator import HomeHubCoordinator
from .reporter import Reporter

PLATFORMS = [Platform.SENSOR, Platform.TODO]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    client = HomeHubClient(async_get_clientsession(hass), entry.data["url"], entry.data["api_key"])
    coordinator = HomeHubCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    coordinator.reporter = Reporter(hass, entry, client)
    await coordinator.reporter.async_start()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    await entry.runtime_data.reporter.async_stop()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
