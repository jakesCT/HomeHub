# HomeHub for Home Assistant

Connect [Home Assistant](https://www.home-assistant.io/) to your home in HomeHub to see maintenance tasks, tick them off and get reminders.

## What you get

| Entity | What it does |
|---|---|
| Maintenance (to-do list) | Your dated tasks. Ticking one off logs it in HomeHub. |
| Overdue maintenance (sensor) | Number of overdue tasks, listed in its `tasks` attribute. |
| Maintenance due soon (sensor) | Number of tasks due in the next 7 days. |

HomeHub is checked every 5 minutes. Tasks without a due date are not shown, and tasks can only be added or edited in HomeHub.

## Before you start

- A HomeHub account with a home set up.
- Home Assistant 2026.10 or newer.
- Home Assistant must be able to reach your HomeHub address.

## 1. Install

### Option A: HACS (recommended)

You need [HACS](https://hacs.xyz/) installed first.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=jakesCT&repository=HomeHub&category=integration)

Use the button above, or:

1. Open **HACS**, then the three-dot menu > **Custom repositories**.
2. Add `https://github.com/jakesCT/HomeHub` with type **Integration**.
3. Search for **HomeHub** and download it.
4. Restart Home Assistant.

### Option B: Manual

1. On this page choose **Code > Download ZIP** and unzip it.
2. Copy the `custom_components/homehub` folder into `config/custom_components/` in Home Assistant (the Samba share or File editor add-ons work for this).
3. Restart Home Assistant.

## 2. Create a key in HomeHub

1. Sign in to HomeHub and select your home.
2. Open **Home Assistant** and choose **Create key**.
3. Copy the key and the HomeHub address. The key is shown only once.

The key only lets Home Assistant see that home's dated tasks and tick them off.

## 3. Connect

1. In Home Assistant go to **Settings > Devices & services > Add integration**.
2. Search for **HomeHub**.
3. Enter the HomeHub address (for example `http://192.168.1.50:8101`) and the key.

Repeat with another key to add a second home.

## Optional: daily phone alert

Create an automation, switch to YAML and paste this. Change `my_house` and `my_phone` to match yours.

```yaml
alias: HomeHub maintenance alert
triggers:
  - trigger: time
    at: "09:00:00"
conditions:
  - condition: numeric_state
    entity_id: sensor.homehub_my_house_overdue_maintenance
    above: 0
actions:
  - action: notify.mobile_app_my_phone
    data:
      title: Home maintenance overdue
      message: "{{ state_attr('sensor.homehub_my_house_overdue_maintenance', 'tasks') | join(', ') }}"
```

## Troubleshooting

| Problem | Fix |
|---|---|
| HomeHub isn't in the Add integration list | Restart Home Assistant, then refresh your browser. |
| "Could not reach HomeHub" | Check the address and port, and that a firewall isn't blocking Home Assistant. |
| "That key was not accepted" | Create a new key in HomeHub and paste all of it. |
| Home Assistant asks for a new key | The old one was removed in HomeHub. Create another. |
| A task is missing | Give it a due date in HomeHub. |
