# Release notes

Releases of the HomeHub integration for Home Assistant. The HomeHub website has its own version numbers.

## 0.4.0 (2026-12-08)

### New
- **Leak alerts:** a wet moisture sensor makes a task in HomeHub and alerts the people on your home straight away.
- **Low batteries:** a low battery makes a task, ticked off when it reads normal again.
- **Run hours:** HomeHub can make a task due after equipment has run a set number of hours.
- All three are off until you turn them on under **Configure**. Needs HomeHub 0.28.0 or newer.

## 0.3.0 (2026-12-07)

### New
- **Storm alerts** sensor: how many weather events to get ready for, with a summary and what is still to do. Needs HomeHub 0.10.0 or newer and a town set for the home.
- Example automation for a storm alert on your phone.

## 0.2.0 (2026-12-07)

### Changed
- Connect by pasting one **connection code** from HomeHub, in place of a separate address and key.
- Install steps for the Home Assistant Marketplace.

### New
- **Reconfigure** an existing connection with a new code, for example after the site address changes.

## 0.1.0 (2026-12-07)

### New
- First release: a maintenance to-do list that logs tasks in HomeHub when you tick them off.
- Sensors for overdue maintenance and maintenance due in the next 7 days.
