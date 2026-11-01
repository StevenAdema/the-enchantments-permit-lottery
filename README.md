# Enchantments Permit Compass

A small Flask planning tool for comparing historical Enchantments permit-lottery award rates. Enter three distinct date-and-zone choices to see their individual historical rates, an illustrative combined estimate, and a same-date zone comparison.

## What the planner shows

- A clear historical award-rate card for every selected choice, including the raw awards and requests behind that rate.
- A visual, **same-date** comparison of all five zones, so the trade-off of changing a zone is explicit.
- Historical weighted comparisons by zone and weekday.
- A conservative explanation of the limits: historical data does not predict a future lottery; small samples can overstate a rate; and the combined estimate assumes independent choice outcomes.

## Data provenance

The raw data in `data/fseprd1162873.csv` contains 2024 lottery outcomes. `main.py` derives `data/2025_lottery.csv` by shifting dates 364 days so the 2024 weekday pattern aligns to a 2025 calendar. The application deliberately calls this out in the interface.

That means the tool is best used to compare relative demand and to identify flexibility—not as an official forecast or a guarantee of a permit.

## Run locally

```sh
./venv/bin/flask --app app run --debug
```

Then visit `http://127.0.0.1:5000`.

## Source files

- `app.py` — input validation, historical-rate calculations, and view model.
- `templates/` — accessible planner and data visualization layout.
- `static/css/styles.css` — responsive visual design and data-chart styles.
- `data/2025_lottery.csv` — calendar-aligned historical rates used by the app.
