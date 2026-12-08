# HomeHub for Home Assistant

Connect [Home Assistant](https://www.home-assistant.io/) to your home in HomeHub to see maintenance tasks, tick them off, get reminders and be warned about storms. It can also tell HomeHub about water leaks, low batteries and run hours.

## What you get

| Entity | What it does |
|---|---|
| Maintenance (to-do list) | Your dated tasks. Ticking one off logs it in HomeHub. |
| Overdue maintenance (sensor) | Number of overdue tasks, listed in its `tasks` attribute. |
| Maintenance due soon (sensor) | Number of tasks due in the next 7 days. |
| Storm alerts (sensor) | Number of weather events to get ready for. The `summary` and `storms` attributes list them and what is still to do. Needs HomeHub 0.10.0 and a town set for the home. |

HomeHub is checked every 5 minutes. Tasks without a due date are not shown, and tasks can only be added or edited in HomeHub.

## Before you start

- A HomeHub account with a home set up.
- Home Assistant 2026.11 or newer (2026.10 works too, using HACS or the manual install).
- Home Assistant must be able to reach your HomeHub site.

## 1. Install

### Option A: Marketplace (recommended)

1. Go to **Settings > Marketplace**. Accept the warning if it's your first time.
2. Choose **Add from link** (top right).
3. Enter `https://github.com/jakesCT/HomeHub` and choose **Add**. Sign in to GitHub if asked (a free account is enough).
4. Open **HomeHub** in the list and choose **Install**.
5. Restart Home Assistant.

On 2026.10, open **HACS** instead and add the same address under **Custom repositories** with type **Integration**.

### Option B: Manual

1. On this page choose **Code > Download ZIP** and unzip it.
2. Copy the `custom_components/homehub` folder into `config/custom_components/` in Home Assistant (the Samba share or File editor add-ons work for this).
3. Restart Home Assistant.

## 2. Create a connection code in HomeHub

1. Sign in to HomeHub and select your home.
2. Open **Home Assistant** and choose **Create code**.
3. Copy the code. It is shown only once.

The code holds the site address and a private key. It only lets Home Assistant see that home's dated tasks and storm alerts, tick tasks off and send sensor readings, so treat it like a password.

## 3. Connect

1. In Home Assistant go to **Settings > Devices & services > Add integration**.
2. Search for **HomeHub**.
3. Paste the connection code.

Repeat with another code to add a second home. If the site address changes, create a new code, then choose **Reconfigure** on the HomeHub entry.

## Optional: leaks, batteries and run hours

Needs HomeHub 0.28.0 or newer. Nothing is sent until you turn it on.

1. In Home Assistant go to **Settings > Devices & services > HomeHub** and choose **Configure**.
2. Turn on what you want:
   - **Water leak sensors** (every `moisture` binary sensor). A leak makes a task and HomeHub alerts the people on the home at once.
   - **Low batteries** (every `battery` sensor, below the level you set). A low one makes a task, ticked off when it reads normal again.
   - **Count run hours for** the equipment you pick. Sensors that report hours are used as they are. For a switch, fan, thermostat or on/off sensor, the time it is on is added up from now.
3. For run hours, open **Home Assistant** in HomeHub and say which task is due after how many hours.

Readings are sent every 5 minutes, and a leak straight away. A sensor that goes offline changes nothing. These alerts depend on your internet connection and both systems running, so keep any siren or shut-off valve automation you have.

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

## Optional: storm phone alert

```yaml
alias: HomeHub storm alert
triggers:
  - trigger: state
    entity_id: sensor.homehub_my_house_storm_alerts
    attribute: summary
conditions:
  - condition: numeric_state
    entity_id: sensor.homehub_my_house_storm_alerts
    above: 0
actions:
  - action: notify.mobile_app_my_phone
    data:
      title: Weather to get ready for
      message: "{{ state_attr('sensor.homehub_my_house_storm_alerts', 'summary') }}"
```

To update the integration, open **HomeHub** under **Settings > Marketplace**, choose **Update**, then restart Home Assistant.

## Troubleshooting

| Problem | Fix |
|---|---|
| HomeHub isn't in the Add integration list | Restart Home Assistant, then refresh your browser. |
| "Could not reach HomeHub" | Check the site opens in a browser. The HomeHub admin may need to correct the site address. |
| "That code was not accepted" | Create a new code and paste all of it. |
| Home Assistant asks for a new code | The old one was removed in HomeHub. Create another. |
| A task is missing | Give it a due date in HomeHub. |

## Release notes

See [Releases](https://github.com/jakesCT/HomeHub/releases) or [CHANGELOG.md](CHANGELOG.md).
