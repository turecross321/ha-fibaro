# ha-fibaro

A Home Assistant dashboard styled after the old Fibaro Home Center mobile app, in Swedish.
All artwork is original SVG (`icons.py` and `build.py`).

- A dashboard strategy: pages are generated from your Home Assistant floors, areas and devices, so new devices show up by themselves
- Category pages, floor and room pages, and Fibaro-style device rows with power consumption
- Confirmation before switching sensitive devices (locks, computers, heating and so on)
- Electricity price (Nordpool), weather and system health pages

## Requirements
Home Assistant with the `button-card` and `kiosk-mode` frontend cards.

## Use
1. `python build.py` writes `dist/fibaro-strategy.js`, `dashboard.json` and `fibaro.yaml`.
2. Put `fibaro.yaml` in your themes folder and reload themes.
3. Copy `dist/fibaro-strategy.js` to `/config/www/` and add `/local/fibaro-strategy.js` as a JavaScript module resource.
4. Create a dashboard with the URL `dashboard-fibaro` and save `dashboard.json` as its configuration.

Add entity ids to `overrides.json` to always require confirmation for them. A few ids (price, weather and sensors in `build.py`,
and the room order in `strategy.src.js`) are specific to one installation: change them to yours.
