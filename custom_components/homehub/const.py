from datetime import timedelta

DOMAIN = "homehub"
SCAN_INTERVAL = timedelta(minutes=5)
DUE_SOON_DAYS = 7
CONF_LEAKS = "leaks"
CONF_BATTERIES = "batteries"
CONF_THRESHOLD = "battery_threshold"
CONF_RUN_ENTITIES = "run_entities"
DEFAULT_THRESHOLD = 20
