# Earthquake Watch for eisy

NEW in 1.1.3: Big earthquake and data-not-answering alerts, plus an optional daily report. NEW in 1.1: Now supports UD Mobile and Alexa direct alerts (requires the [Alexa Devices plugin](https://github.com/macjeff/alexa-devices-eisy)).

![Earthquake Watch](earthquake-watch.png)

Earthquake Watch tells you when an earthquake happens near you, with its size, distance, direction, depth and time, so your programs can alert you. It also shows the biggest quake in the world this week and the closest one to you. Free U.S. Geological Survey data, no account and no key.

- New Quake: the one to use for alerts. It shows the biggest quake first reported in the last 30 minutes, then returns to No Quake
- Latest Quake: the most recent one near you, plus how many in the last 24 hours and 7 days
- Biggest This Week: the largest near you in the last 7 days
- Biggest In World: the largest anywhere in the last 7 days
- Closest To You: the nearest one of magnitude 2.5 or more in the last 7 days, however far away
- Each shows the size in words (Very Small to Great), magnitude, miles, direction from you, minutes ago, depth and place, for your programs and notifications
- You choose how far out to look (200 miles to start) and the smallest quake to show (2.5 to start)
- A Test Quake button shows a pretend quake, labeled TEST, for 5 minutes so you can try your programs
- Checks every 5 minutes, with Update Now and Restart Plugin buttons

Program ideas: if New Quake Magnitude is at least 4.0, send a notification; if New Quake Distance is less than 50 miles and Magnitude is at least 3.0, warn everyone.

Setup: enter your ZIP code and Save. Outside the U.S., enter your latitude and longitude instead.

Good to know: this is not an early warning system. Quakes appear minutes after they happen, numbers can change as the U.S. Geological Survey reviews them, and internet, power or the service can fail, so do not rely on it for safety. Your ZIP code is sent to the free zippopotam.us service (place data from GeoNames, CC BY 4.0) to find your map position. Earthquake data courtesy of the U.S. Geological Survey. Not affiliated with them.

## Phone alerts (UD Mobile)

Supports direct UD Mobile alerts, with no program to write: a new earthquake within your distance (size and how far away), a big earthquake (magnitude 6 or more) anywhere in the world in the last 24 hours, and the earthquake data not answering. Off until you turn them on.

1. On your phone, install the UD Mobile app, sign in to this eisy and allow notifications.
2. In this plugin's Configuration, add a custom parameter named `phone_alerts` with the value `yes`, and Save.
3. Optional: to alert one UD Mobile group only, add `alert_group` with the group's name exactly as UD Mobile shows it.
4. Optional: add `alert_skip` with the alerts you do not want, separated by commas: quake (near you), world quake (big ones anywhere), quake feed (data not answering).
5. Reload the eisy page, open the Earthquake Watch Controller node and press **Send Test Alert**.

## Alexa alerts

Supports Alexa alerts (requires the Alexa Devices plugin): your Echo or speaker group says the same alerts. Off until you turn them on.

1. Install **Alexa Devices**, version 2.2 or newer (2.1 works with Echo numbers only), from the eisy plugin store, and sign it in to Amazon. Page: https://github.com/macjeff/alexa-devices-eisy Forum: https://forum.universal-devices.com/topic/47873-alexa-devices-21-speaks-for-other-plugins/
2. In this plugin's Configuration, add `alexa_alerts` with the value `yes`, and Save.
3. Choose the Echo (optional): see **Pick which Echo speaks** below. Leave `alexa_device` empty and every Echo speaks.
4. Optional: `alexa_message` for your own wording, with {what} where the alert goes. Start it with `[announce]` for a chime.
5. Press **Send Test Alert**. The Echo says it within a few seconds.

- **alexa_device**: which Echo or speaker group speaks. Leave it empty and every Echo speaks. To use one, type its **name** (for example `Kitchen`) or its **number** (for example `5`). Capitals, spaces and apostrophes do not matter: `Jeffs office` finds Jeff's office. Names need Alexa Devices 2.2 or newer. See "Pick which Echo speaks" below for how to find the name and the number.

### Pick which Echo speaks

By default every Echo speaks. To use just one:

1. In eisy-ui, open the **Alexa Devices** plugin and click its **Announcements** node.
2. Press **Set Target**. The list shows every Echo and speaker group with its number, like **Kitchen (5)** or **Jeffs office (11)**. Do not choose one; just read it and close the list.
3. Open this plugin's **Configuration** page, add the setting **alexa_device**, and type the name (`Kitchen`) or the number (`5`). Press **Save**.
4. Press **Send Test Alert** on this plugin's controller node and listen. The Echo you picked should speak.

Good to know:
- A name or a number both work. Names are easier to read; numbers are shorter.
- If two Echos have similar names, type the whole name. A name that fits two Echos is refused, and the log says so.
- If the name matches no Echo, nothing is spoken and the log says "no Echo called ...". Check the spelling against the Set Target list.
- Speaker groups work too, so one group can reach many Echos.
- If you ever delete and reinstall Alexa Devices, names keep working, but numbers might change. Check the Set Target list again.
- To pick the Echo for one message only, start `alexa_message` with `[device Kitchen]` or `[device 5]`. Start it with `[announce]` for the announcement chime. You can use both: `[device Kitchen] [announce] Heads up. {what}`.

`alert_skip` applies to both. Alerts are checked once a minute, starting a few minutes after the plugin starts. They are extra notice only.

## Daily report

For one message a day with the quake count near you in the last 24 hours and 7 days, the closest quake and the biggest one in the world this week, add the setting `report_time` with a time such as `7:00 AM` or `07:00`, and Save. It goes to UD Mobile if `phone_alerts` is yes and is spoken if `alexa_alerts` is yes. Optional: `report_group` sends it to another UD Mobile group than `alert_group`. Without `report_time` there is no report. To try it now, press **Send Test Alert** on the controller node; it sends the report too. If the plugin was not running at that time, the report waits for the next day.

## Plugin notices

The messages this plugin shows on its own page about a problem (a failed sign-in, a lost connection and the like) can also alert you. Each is a separate setting, off until you add it: add a custom parameter named `Alert on plugin problem to UD Mobile` with the value `yes`, and/or one named `Alert on plugin problem to Alexa` with the value `yes`, then Save. Optional: `notice_group` sends the UD Mobile ones to another group than `alert_group`. Each problem is sent once, when it first appears. Alexa speaks on the Echo or speaker group set in `alexa_device` (empty or 0 is All Devices) and needs the Alexa Devices plugin.

## Changelog

### 1.1.4 - December 30, 2026
- New: the Echo for Alexa alerts can be chosen by its name or its number, and the Alexa instructions are rewritten step by step.

### 1.1.3 - December 28, 2026

- New alerts: a big earthquake (magnitude 6 or more) anywhere in the world in the last 24 hours, and the earthquake data not answering. `alert_skip` can turn each off.
- New daily report: add `report_time` for one message a day with the quake counts, the closest quake and the biggest in the world this week.

### 1.1.0 - December 27, 2026

- New: direct UD Mobile alerts and Alexa alerts, off until you turn them on
- New: Send Test Alert command on the controller node

1.0.0 - December 27, 2026
- First store release.

FULLY COMPATIBLE WITH NEW EISY PLUGINS.
