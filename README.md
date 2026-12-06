# EV Fleet Studio

EV Fleet Studio is a Monte Carlo model of an illustrative fleet of 1,000 electric vehicles, with a dashboard to explore it. I wrote it in Python with Streamlit and Plotly.

![Drivers page](docs/screenshots/drivers.png)

## What the model does

I started from two plain questions about six types of driver. When do they plug in at home? How full is the battery when they do? Then the questions on top. How much charging can move to cheaper half-hours? What is that worth? What does it cost the driver? How firmly could it be promised?

Each EV has its own habits: how far it drives, when it gets home, when it leaves and how often it skips a night. The model draws a week for every EV from those habits and tracks each battery half-hour by half-hour. It does this for many simulated weeks, so the spread across weeks shows the uncertainty. Weather and wholesale prices are drawn the same way, one path per week shared by every driver.

Each week runs twice on the same random draws. Once with ordinary charging, where the car charges as soon as it is plugged in. Once with smart charging, where each car plans its session at plug-in and fills the cheapest half-hours before it is due to leave. The difference between the two is the effect of smart charging alone.

## What the dashboard shows

- **Overview.** The fleet's charging over the week, unmanaged against smart, with P10 to P90 bands across simulated weeks.
- **Drivers.** Plug-in times, battery level at plug-in, sessions and one EV's own week.
- **Smart charging.** What moved, when, what it saved and what it cost the driver.
- **Trading, Supplier and Partners.** The same plan seen by a trading desk, an energy supplier, a household and other partners.
- **Replay.** One simulated week played back half-hour by half-hour, for the fleet or one EV.
- **Compare.** Two runs side by side on the same random weeks, so the difference is only the change you made.
- **How it works.** The method, every assumption with its source, and the limits.

You can change any assumption under **Edit assumptions** and click **Run simulation**.

![Overview page](docs/screenshots/overview.png)

![How it works page](docs/screenshots/how-it-works.png)

## Assumptions and limits

This is a synthetic, illustrative model. It is not calibrated to real fleet data.

- The six driver archetypes are values I chose to give six distinct, plausible home-charging patterns. The table and my reasoning are in [docs/explainers/archetype-assumptions.md](docs/explainers/archetype-assumptions.md).
- The wholesale prices are synthetic. Their daily shape was fitted once to public Elexon half-hourly data.
- Plug-in timing and battery level are compared with the public CNZ report "Learning from Intelligent Octopus" (May 2022). It is context, not a target.
- Every £ figure is an illustrative valuation of an energy difference. None is a tariff, a bill or a settlement.
- It is EV-only, with one national price. There are no home batteries, heat pumps, solar, vehicle-to-grid or real network limits.

The app lists everything it cannot answer under How it works ▸ Limits.

## Run it yourself

You need Python 3.12 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync --frozen --group dev
uv run --frozen streamlit run streamlit_app.py
```

Open http://localhost:8501. The app opens on a saved run of 300 EVs over 50 simulated weeks, so every page has numbers straight away. The model only runs when you click **Run simulation**.

Runs are capped by default so the app is safe on a small shared host: one run at a time, and at most 15,000 EV-weeks (fleet size × simulated weeks). To run the full 1,000 EVs over 100 weeks on your own machine, switch the caps off:

```bash
EVFS_MAX_EV_WEEKS=off EVFS_MAX_CONCURRENT_RUNS=off uv run --frozen streamlit run streamlit_app.py
```

A full-size run takes about two to three minutes and about 2 GB of memory.

## Checks

```bash
uv run --frozen --group dev ruff check .
uv run --frozen --group dev pytest -m "not slow"
```

The slow tests execute the notebooks end to end.

## Project layout

```
streamlit_app.py              entry point: navigation, run bar, page
src/ev_fleet_studio/model/    the model: assumptions, sampling, physics, smart charging, summaries
src/ev_fleet_studio/ui/       the dashboard: run bar, pages and views, chart style
scripts/                      build the saved run, archetype runs, checks
notebooks/                    a walkthrough and one notebook per area of the model
docs/                         code guide and the explainers shown in the app
tests/                        model and dashboard tests
```

To host it on Streamlit Community Cloud, see [DEPLOY.md](DEPLOY.md).

## Licence

MIT. See [LICENSE](LICENSE).
