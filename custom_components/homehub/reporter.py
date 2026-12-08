"""Send leak, battery and run-hour readings to HomeHub. Off until switched on under Configure."""
import logging
import time

from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store

from .api import AuthError, HomeHubError
from .const import (CONF_BATTERIES, CONF_LEAKS, CONF_RUN_ENTITIES, CONF_THRESHOLD, DEFAULT_THRESHOLD, DOMAIN,
                    SCAN_INTERVAL)

_LOGGER = logging.getLogger(__name__)

OFFLINE = (STATE_UNAVAILABLE, STATE_UNKNOWN)
RUNNING = ("heating", "cooling", "drying", "fan")  # a thermostat's hvac_action while equipment runs
PER_HOUR = {None: 1, "h": 1, "hr": 1, "hrs": 1, "hours": 1, "min": 60, "s": 3600, "d": 1 / 24}
HYSTERESIS = 5  # a battery must climb this far above the threshold to count as replaced


def active(state):
    """True or False for equipment running, None when it can't be told."""
    if state is None or state.state in OFFLINE:
        return None
    if state.domain == "climate":
        action = state.attributes.get("hvac_action")
        return None if action is None else action in RUNNING
    return state.state == STATE_ON


def number(text):
    try:
        value = float(text)
    except (TypeError, ValueError):
        return None
    return value if 0 <= value < float("inf") else None


class Reporter:
    def __init__(self, hass, entry, client):
        self.hass = hass
        self.entry = entry
        self.client = client
        options = entry.options
        self.leaks = options.get(CONF_LEAKS, False)
        self.batteries = options.get(CONF_BATTERIES, False)
        self.threshold = options.get(CONF_THRESHOLD, DEFAULT_THRESHOLD)
        run = options.get(CONF_RUN_ENTITIES, [])
        self.meters = [e for e in run if e.startswith("sensor.")]      # already count hours
        self.switched = [e for e in run if not e.startswith("sensor.")]  # we count their time on
        self._store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.runtime")
        self._seconds = {}
        self._since = {}
        self._warned = False

    async def async_start(self):
        # Nothing is sent until Configure has been saved at least once.
        if not self.entry.options:
            return
        self._seconds = await self._store.async_load() or {}
        entry = self.entry
        if self.switched:
            entry.async_on_unload(async_track_state_change_event(self.hass, self.switched, self._switched_changed))
        entry.async_on_unload(async_track_time_interval(self.hass, self._periodic, SCAN_INTERVAL))
        entry.async_on_unload(self.hass.bus.async_listen("state_changed", self._leak_now, event_filter=self._is_leak))
        entry.async_on_unload(async_at_started(self.hass, self._periodic))

    async def async_stop(self):
        if self.switched:
            self._count()
            await self._store.async_save(self._seconds)

    @callback
    def _is_leak(self, data):
        """A leak sensor has just turned wet."""
        new, old = data.get("new_state"), data.get("old_state")
        return bool(self.leaks and new and new.domain == "binary_sensor" and new.state == STATE_ON
                    and new.attributes.get("device_class") == "moisture" and (old is None or old.state != STATE_ON))

    async def _leak_now(self, event):
        await self.async_report()

    @callback
    def _switched_changed(self, event):
        self._count()

    def _count(self):
        """Add up time on since the last look. Time while Home Assistant is stopped is not counted."""
        now = time.monotonic()
        for entity_id in self.switched:
            started = self._since.pop(entity_id, None)
            if started is not None:
                self._seconds[entity_id] = self._seconds.get(entity_id, 0) + now - started
            if active(self.hass.states.get(entity_id)):
                self._since[entity_id] = now

    async def _periodic(self, *_):
        await self.async_report()

    def snapshot(self):
        leaks, batteries, hours, watching = [], [], [], []
        for state in self.hass.states.async_all(["binary_sensor", "sensor"]):
            kind = state.attributes.get("device_class")
            reading = {"id": state.entity_id, "name": state.name}
            if self.leaks and kind == "moisture" and state.domain == "binary_sensor":
                watching.append(state.entity_id)
                if state.state in (STATE_ON, STATE_OFF):
                    leaks.append({**reading, "wet": state.state == STATE_ON})
            elif self.batteries and kind == "battery":
                if state.domain == "binary_sensor":  # on means low
                    watching.append(state.entity_id)
                    if state.state in (STATE_ON, STATE_OFF):
                        batteries.append({**reading, "level": None, "low": state.state == STATE_ON})
                elif state.attributes.get("unit_of_measurement") == "%":
                    watching.append(state.entity_id)
                    level = number(state.state)
                    if level is not None and level <= 100:
                        low = True if level < self.threshold else False if level >= min(self.threshold + HYSTERESIS, 100) else None
                        batteries.append({**reading, "level": level, "low": low})
        for entity_id in self.meters:
            watching.append(entity_id)
            state = self.hass.states.get(entity_id)
            value = number(state.state) if state else None
            unit = state.attributes.get("unit_of_measurement") if state else None
            if value is not None and unit in PER_HOUR:
                hours.append({"id": entity_id, "name": state.name, "hours": value / PER_HOUR[unit]})
        self._count()
        for entity_id in self.switched:
            watching.append(entity_id)
            state = self.hass.states.get(entity_id)
            if state:
                hours.append({"id": entity_id, "name": state.name,
                              "hours": round(self._seconds.get(entity_id, 0) / 3600, 3)})
        # HomeHub takes 100 of each; put the ones needing attention first.
        leaks.sort(key=lambda r: not r["wet"])
        batteries.sort(key=lambda r: r["low"] is not True)
        return {"watching": watching[:300], "leaks": leaks[:100], "batteries": batteries[:100], "hours": hours[:100]}

    async def async_report(self):
        data = self.snapshot()
        if self.switched:
            self._store.async_delay_save(lambda: self._seconds, 30)
        try:
            await self.client.sensors(data)
        except AuthError:
            return  # the regular refresh asks for a new code
        except HomeHubError as error:
            if not self._warned:
                _LOGGER.warning("Could not send sensor readings to HomeHub (needs HomeHub 0.28.0 or newer): %s", error)
                self._warned = True
            return
        self._warned = False
