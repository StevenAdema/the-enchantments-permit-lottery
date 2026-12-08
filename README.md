# 🏔️ Enchantments Permit Compass

A friendly Flask planner for the Enchantments permit lottery. Pick three entry dates and zones, and the site shows how those same requests performed in the **2024 lottery**: the award rate for each choice, an illustrative chance of receiving any permit, and the other zones available on those dates.


## ✨ How the planner works

The season covers five zones. An application can list **three** preferred date-and-zone combinations, and it can receive only **one** permit.

| Zone | What you'll compare |
| --- | --- |
|  Core Enchantment | The classic core route |
|  Colchuck | Colchuck Lake access |
|  Stuart | Stuart Lake access |
|  Snow | Snow Lakes access |
|  Eightmile | Eightmile / Caroline access |

1.  The home page opens with an **example plan**, so the charts are visible before you type anything.
2.  Submitting the form sends three date and zone pairs to Flask.
3.  The app checks that each choice is complete, inside the historical season, a known zone, and not a duplicate.
4.  Each valid pair is looked up in `data/2025_lottery.csv`. The card shows awards, requests, and the award rate (`awards ÷ requests`).
5.  A combined figure estimates the chance that **at least one** choice would have been awarded, treating the three historical rates as independent: `1 − ∏(1 − pᵢ)`. The page states the limit of that shortcut: the choices can be correlated, and one application still yields at most one permit.
6.  For each selected date, horizontal bars compare all five zones. If another zone on that date had a higher historical rate, the flexibility note names the gap.
7.  Two season-wide charts sit underneath: a request-weighted award rate by zone, and the same rate by weekday.

Dates on the form are limited to the published season, so a choice outside that window cannot be submitted.

## 📄 From the Forest Service PDF to a rate table

The 2024 results were published as a Forest Service PDF (`fseprd1162873`), not as a table ready to chart. Most of the project was turning that report into **one row per date and zone**.

** Read the report.** PyPDF2 extracted the PDF text. Each application was a wide record: three preferred entry dates, three preferred zones, and, when the application won, the awarded date and entrance.

** Reshape applications into requests.** Those three preference pairs were unpivoted so each request became its own row. Requests were counted by date and zone. Awards were counted from the awarded date and entrance, then joined back onto the request counts. The award rate is `100 × awarded ÷ applications`, rounded to one decimal.

** Clean the labels.** Zone names were inconsistent in the source. `Stuart  Zone` carried an extra space, and `Eightmile/Caroline Zone` was renamed to `Eightmile Zone` so the five zones match the names used in the interface. Empty award rates were filled with zero.

** Keep the weekdays, change the year.** The cleaned 2024 dates were shifted forward **364 days** (exactly 52 weeks) to land on the 2025 calendar without moving Saturday demand onto a Wednesday. The app loads that shifted file and says so in the form: the numbers are 2024 outcomes shown on matching 2025 weekdays.

`main.py` runs that pipeline. `utils/func_utils.py` holds the extract, reshape, zone cleanup, date shift, and the exploratory plots used while checking the table. `app.py` only reads the finished CSV.

## 🚀 Run locally

```sh
./venv/bin/flask --app app run --debug
```

Then visit [http://127.0.0.1:5000](http://127.0.0.1:5000).

## 📸 Screenshot

<img src="img/site_img_capture.png" alt="Permit Compass showing three selected date-and-zone choices, their historical award rates, and same-date zone comparisons" width="100%">
