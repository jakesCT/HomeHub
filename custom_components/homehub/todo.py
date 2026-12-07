from datetime import date

from homeassistant.components.todo import TodoItem, TodoItemStatus, TodoListEntity, TodoListEntityFeature
from homeassistant.exceptions import HomeAssistantError

from .api import AuthError, HomeHubError
from .coordinator import HomeHubEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([MaintenanceList(entry.runtime_data)])


class MaintenanceList(HomeHubEntity, TodoListEntity):
    _attr_name = "Maintenance"
    _attr_supported_features = TodoListEntityFeature.UPDATE_TODO_ITEM

    def __init__(self, coordinator):
        super().__init__(coordinator, "maintenance")

    @property
    def todo_items(self):
        return [TodoItem(uid=str(t["id"]), summary=t["title"], status=TodoItemStatus.NEEDS_ACTION,
                         due=date.fromisoformat(t["due"]),
                         description=" · ".join(filter(None, [t["section"], t["item"]])))
                for t in self.coordinator.data["tasks"]]

    async def async_update_todo_item(self, item: TodoItem) -> None:
        if item.status != TodoItemStatus.COMPLETED:
            raise HomeAssistantError("Edit tasks in HomeHub. Here you can only tick them off.")
        task = next((t for t in self.coordinator.data["tasks"] if str(t["id"]) == item.uid), None)
        if not task:
            return
        try:
            await self.coordinator.client.done(task["id"], task["due"])
        except (AuthError, HomeHubError) as error:
            raise HomeAssistantError("HomeHub did not accept the change") from error
        await self.coordinator.async_refresh()
