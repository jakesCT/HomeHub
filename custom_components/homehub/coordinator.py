import logging

from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator, UpdateFailed

from .api import AuthError, HomeHubError
from .const import DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


class HomeHubCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry, client):
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=SCAN_INTERVAL)
        self.client = client

    async def _async_update_data(self):
        try:
            return await self.client.home()
        except AuthError as error:
            raise ConfigEntryAuthFailed("The HomeHub key was removed") from error
        except HomeHubError as error:
            raise UpdateFailed(str(error)) from error


class HomeHubEntity(CoordinatorEntity[HomeHubCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key):
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name=f"HomeHub {coordinator.data['home']['name']}",
            entry_type=DeviceEntryType.SERVICE, configuration_url=entry.data["url"])
