# Earthquake Watch for eisy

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

FULLY COMPATIBLE WITH NEW EISY PLUGINS.

## Changelog

1.0.0 - December 27, 2026
- First store release.
