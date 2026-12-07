from datetime import date, timedelta

from homeassistant.components.sensor import SensorEntity

from .const import DUE_SOON_DAYS
from .coordinator import HomeHubEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    async_add_entities([TaskCount(coordinator, "overdue", "Overdue maintenance", "mdi:alert-circle-outline"),
                        TaskCount(coordinator, "due_soon", "Maintenance due soon", "mdi:calendar-clock"),
                        StormAlerts(coordinator)])


class TaskCount(HomeHubEntity, SensorEntity):
    def __init__(self, coordinator, key, name, icon):
        super().__init__(coordinator, key)
        self._key = key
        self._attr_name = name
        self._attr_icon = icon

    def _matching(self):
        tasks = self.coordinator.data["tasks"]
        if self._key == "overdue":
            return [t for t in tasks if t["overdue"]]
        limit = (date.fromisoformat(self.coordinator.data["today"]) + timedelta(days=DUE_SOON_DAYS)).isoformat()
        return [t for t in tasks if not t["overdue"] and t["due"] <= limit]

    @property
    def native_value(self):
        return len(self._matching())

    @property
    def extra_state_attributes(self):
        return {"tasks": [f"{t['title']} ({t['section']}, due {t['due']})" for t in self._matching()]}


class StormAlerts(HomeHubEntity, SensorEntity):
    """How many weather events to get ready for, with what is still to do."""

    _attr_name = "Storm alerts"
    _attr_icon = "mdi:weather-snowy-heavy"

    def __init__(self, coordinator):
        super().__init__(coordinator, "storm_alerts")

    def _storms(self):
        # An older HomeHub site sends no weather at all.
        return self.coordinator.data.get("weather", [])

    @property
    def native_value(self):
        return len(self._storms())

    @property
    def extra_state_attributes(self):
        storms = self._storms()
        return {
            "summary": "; ".join(f"{s['title']}, {s['when']}" for s in storms),
            "storms": [{k: s[k] for k in ("title", "start", "end", "detail", "to_do", "guests")} for s in storms],
        }
