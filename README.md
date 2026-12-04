# ha-fibaro

A Home Assistant dashboard styled after the old Fibaro Home Center mobile app, in Swedish.
All artwork is original SVG (`icons.py` and `build.py`).

- Category pages with floor tabs, room tiles and Fibaro-style device rows
- Live tiles, press and page animations
- Electricity price (Nordpool), weather and system health pages

## Requirements
Home Assistant with the `button-card` and `kiosk-mode` frontend cards.

## Use
1. `python build.py` writes `dashboard.json` and `fibaro.yaml`.
2. Put `fibaro.yaml` in your themes folder and reload themes.
3. Create a dashboard with the URL `dashboard-fibaro` and save `dashboard.json` as its configuration.

Entity ids and room names are specific to one installation (and anonymized here): edit `ROOMS` in `build.py`.
