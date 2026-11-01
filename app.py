"""Historical Enchantments lottery planner.

The project calendar maps 2024 outcomes onto 2025 dates while preserving
weekdays. The calculator treats that evidence as a comparison aid—not a
prediction of a future lottery—and uses date/zone choices to reveal trade-offs.
"""

import csv
import os
import re
from collections import defaultdict
from datetime import datetime

from flask import Flask, render_template, request


app = Flask(__name__)

CSV_PATH = os.path.join(os.path.dirname(__file__), "data", "2025_lottery.csv")
ZONE_ORDER = [
    "Eightmile Zone",
    "Stuart Zone",
    "Colchuck Zone",
    "Core Enchantment Zone",
    "Snow Zone",
]
ZONE_ALIASES = {
    "Eightmile/Caroline Zone": "Eightmile Zone",
    "Stuart  Zone": "Stuart Zone",
}
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DEFAULT_SELECTIONS = [
    ("2025-08-02", "Core Enchantment Zone"),
    ("2025-08-02", "Colchuck Zone"),
    ("2025-08-02", "Snow Zone"),
]


def load_data(csv_path=CSV_PATH):
    """Load and normalize the provided historical lottery CSV."""
    lookup = {}
    with open(csv_path, "r", newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            date = datetime.strptime(row["application_date"], "%Y-%m-%d").date().isoformat()
            zone = ZONE_ALIASES.get(row["zone"].strip(), row["zone"].strip())
            lookup[(date, zone)] = {
                "date": date,
                "zone": zone,
                "applications": int(parse_number(row["applications"])),
                "awarded": int(parse_number(row["awarded"])),
                "rate": parse_number(row["percentage_awarded"]),
            }
    return lookup


def parse_number(value):
    """Read a numeric CSV cell while safely ignoring an accidental suffix."""
    match = re.search(r"-?\d+(?:\.\d+)?", str(value or ""))
    return float(match.group()) if match else 0.0


DATA = load_data()
AVAILABLE_DATES = sorted({date for date, _ in DATA})
DATE_MIN, DATE_MAX = AVAILABLE_DATES[0], AVAILABLE_DATES[-1]


def rate_tier(rate):
    if rate >= 12:
        return "higher"
    if rate >= 6:
        return "moderate"
    if rate >= 2:
        return "limited"
    return "tight"


def rate_label(rate):
    return {
        "higher": "Higher historical rate",
        "moderate": "Moderate historical rate",
        "limited": "Limited historical rate",
        "tight": "Very competitive",
    }[rate_tier(rate)]


def calculate_combined_probability(selections):
    """Return an independence-based 'at least one' planning estimate.

    Choice outcomes may be correlated and a single application can receive only
    one permit. The UI makes this limitation explicit.
    """
    no_award_probability = 1.0
    for date, zone in selections:
        no_award_probability *= 1 - (DATA[(date, zone)]["rate"] / 100)
    return round((1 - no_award_probability) * 100, 1)


def validate_input(selections):
    seen = set()
    for position, (date, zone) in enumerate(selections, start=1):
        if not date or not zone:
            return False, f"Choice {position} needs both a date and a zone."
        if (date, zone) in seen:
            return False, f"Choice {position} repeats a date and zone already in your plan."
        seen.add((date, zone))
        if zone not in ZONE_ORDER:
            return False, f"Choice {position} uses an unknown permit zone."
        if date not in AVAILABLE_DATES:
            return False, (
                f"Choice {position} is outside the historical dataset "
                f"({DATE_MIN} to {DATE_MAX})."
            )
    return True, ""


def zone_options_for_date(date, selected_zone):
    options = []
    for zone in ZONE_ORDER:
        record = DATA[(date, zone)]
        options.append({**record, "selected": zone == selected_zone, "tier": rate_tier(record["rate"]), "width": 0})
    highest_rate = max(option["rate"] for option in options) or 1
    for option in options:
        option["width"] = round((option["rate"] / highest_rate) * 100, 1)
    return sorted(options, key=lambda option: option["rate"], reverse=True)


def build_plan(selections):
    choices = []
    opportunities = []
    for position, (date, zone) in enumerate(selections, start=1):
        record = DATA[(date, zone)]
        options = zone_options_for_date(date, zone)
        best = options[0]
        lift = round(best["rate"] - record["rate"], 1)
        choice = {
            **record,
            "position": position,
            "tier": rate_tier(record["rate"]),
            "label": rate_label(record["rate"]),
            "date_label": datetime.strptime(date, "%Y-%m-%d").strftime("%a, %b %-d"),
            "options": options,
            "best": best,
            "lift": lift,
        }
        choices.append(choice)
        if best["zone"] != zone and lift > 0:
            opportunities.append(choice)

    total_apps = sum(record["applications"] for record in DATA.values())
    total_awarded = sum(record["awarded"] for record in DATA.values())
    return {
        "choices": choices,
        "combined_rate": calculate_combined_probability(selections),
        "opportunities": sorted(opportunities, key=lambda choice: choice["lift"], reverse=True),
        "total_requests": total_apps,
        "total_awarded": total_awarded,
        "overall_rate": round(100 * total_awarded / total_apps, 1),
    }


def build_benchmarks():
    zone_totals = defaultdict(lambda: {"applications": 0, "awarded": 0})
    day_totals = defaultdict(lambda: {"applications": 0, "awarded": 0})
    for record in DATA.values():
        zone_totals[record["zone"]]["applications"] += record["applications"]
        zone_totals[record["zone"]]["awarded"] += record["awarded"]
        weekday = datetime.strptime(record["date"], "%Y-%m-%d").strftime("%A")
        day_totals[weekday]["applications"] += record["applications"]
        day_totals[weekday]["awarded"] += record["awarded"]

    zones = []
    for zone in ZONE_ORDER:
        total = zone_totals[zone]
        rate = round(100 * total["awarded"] / total["applications"], 1)
        zones.append({"zone": zone, "rate": rate, "tier": rate_tier(rate)})
    largest_zone_rate = max(row["rate"] for row in zones)
    for row in zones:
        row["width"] = round(row["rate"] / largest_zone_rate * 100, 1)

    weekdays = []
    for weekday in WEEKDAYS:
        total = day_totals[weekday]
        rate = round(100 * total["awarded"] / total["applications"], 1)
        weekdays.append({"weekday": weekday, "short": weekday[:3], "rate": rate})
    largest_day_rate = max(row["rate"] for row in weekdays)
    for row in weekdays:
        row["height"] = round(row["rate"] / largest_day_rate * 100, 1)
    return {"zones": zones, "weekdays": weekdays}


BENCHMARKS = build_benchmarks()


@app.route("/", methods=["GET", "POST"])
def index():
    selections = DEFAULT_SELECTIONS
    error_message = ""
    is_example = request.method == "GET"
    if request.method == "POST":
        selections = [
            (request.form.get(f"date{number}", ""), request.form.get(f"zone{number}", ""))
            for number in range(1, 4)
        ]
        valid, error_message = validate_input(selections)
        if not valid:
            selections = [(date or DATE_MIN, zone or ZONE_ORDER[0]) for date, zone in selections]

    plan = build_plan(selections)
    return render_template(
        "index.html",
        plan=plan,
        selections=selections,
        zones=ZONE_ORDER,
        date_min=DATE_MIN,
        date_max=DATE_MAX,
        benchmarks=BENCHMARKS,
        error_message=error_message,
        is_example=is_example,
    )


if __name__ == "__main__":
    app.run(debug=True)
