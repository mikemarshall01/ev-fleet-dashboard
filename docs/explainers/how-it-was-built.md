# How this was built

This is how EV Fleet Studio is put together: the architecture, the main decisions and why, how it is checked, and what I got wrong along the way.

I gave Python the model because NumPy, SciPy and statsmodels suit stock-flow simulation (tracking a stock, here battery energy, as flows move it), random sampling and time-series generation. A Streamlit and Plotly dashboard can then read and draw the results without a second application layer.

## Architecture

Python owns the physical stock-flow model, the synthetic market paths, the planning and decision logic, aggregation, and any replay or comparison. Streamlit, Plotly and pandas only read and draw validated results; they never recalculate physics, policy or money. A full Monte Carlo run starts only from an explicit **Run** click. Opening the app, editing a draft, moving between pages and ordinary reruns never start one.

The core model lives in `src/ev_fleet_studio/model/`, one concern per module: `assumptions.py` (every value), `clock.py` (the UTC grid), `settings.py` (run shape types), `sampling.py` (every random draw), `physics.py` (the half-hour energy balance), `action.py` (price-optimised smart home charging and its cost), `forecast.py` (the one runner, `run_forecast`), `summaries.py` (everything derived after a run, and Compare) and `individual.py` (one EV's replay). Trading (`market.py`), events (`events.py`), firm MW (`availability.py`, `product.py`), the supplier view (`supplier.py`) and households (`household.py`) read the same run and add no physics of their own.

Two models are offered: **no action**, where each EV charges at full power from plug-in until it reaches its target, and **smart charging**, which plans each home session against the forecast prices instead. Smart charging is the default. Both simulate every EV, in every simulated week, at half-hour resolution, from persistent per-EV traits through daily trips, home connection and charging. Fleet, archetype and individual figures all come from the same per-EV state, summed within a week before any percentile is taken.

The dashboard has nine pages (How it works, Overview, Drivers, Smart charging, Trading, Supplier, Partners, Replay, Compare), a run bar with a model control, status chip, Edit assumptions dialog and Run button, and a history of the last three runs. Every chart is Plotly, drawn through one shared template in `ui/style.py`.

## The explicit model and the action model

An earlier design treated an archetype's plug-in and plug-out clocks as if they described a whole journey away from home. I corrected this: those clocks are evidence the car was connected, not a trip's start and end. The model instead samples a persistent population, then daily trips, home connections and weather per EV per week, and derives plug-in state and state of charge from the battery stock-flow.

When a trip would take a battery below a top-up threshold (10% SoC by default), the EV tops up at a public charger to a target (80%) and carries on, so no EV strands. Runs start settled: every EV opens at 80% SoC and runs a seven-day warm-up before the study week. There is one home charging power for every EV, 7 kW by default.

The action model gives each simulated week its own day-ahead price path, from a net-demand and illustrative merit-order supply model with an intraday close as the realised price (`sampling.generate_market_price_paths`). The smart charger plans each home session at plug-in: knowing the EV's stock, the archetype's typical departure time minus a safety margin, and that week's day-ahead path, it fills the cheapest half-hours up to the home charging power (`action.plan_cheapest_slots`). If the EV leaves early, the rest of the plan is missed and the shortfall is priced.

## Key decisions and why

- **Explicit per-EV stock-flow.** Using connection clocks as a stand-in for travel is physically wrong, so every EV drives, plugs in and charges explicitly.
- **Illustrative pricing, always labelled.** Public charging is priced at an editable £0.79/kWh, not a tariff, and no "real cash" total is shown.
- **A fixed UTC horizon across a clock change.** The study is always 336 UTC half-hours from London noon, so a clock change does not silently shorten or lengthen it, and a noon-to-noon block holds a whole overnight session.
- **One assumptions module.** `model/assumptions.py` holds every value with its unit, evidence kind, source and meaning, and the Edit assumptions dialog is generated from it.
- **scipy.stats and statsmodels for sampling.** Independent draws use named `scipy.stats` distributions on the run's one `np.random.default_rng(seed)`; price noise is an AR(1) from statsmodels. Each channel takes a fixed number of draws, so editing one assumption leaves every other channel unchanged and Compare keeps matched futures.
- **No stranding.** Threshold top-ups replaced stranding rules, because a stranded EV made the rest of its week meaningless.
- **Compare from slim run records.** Run history keeps only the frames Compare needs, so only the latest run holds a full result in memory.

## Checks

The test suite runs `ruff check` and `pytest`. The fast tests (`pytest -m "not slow"`) cover the model, the summaries and every dashboard view; the slow ones execute the notebooks end to end.

The physics kernel is checked against a slow, plain-Python scalar version of the same rules (`tests/fixtures/scalar_kernel_oracle.py`), and the energy balance is checked for conservation: every kWh that enters a battery is driven, stored or accounted for. Chart values are recomputed independently of the rendering code, for example fleet bands against a direct group-by quantile over weeks, and per-EV replays summed back to the fleet total. `scripts/axe_audit.py` starts the app in a real browser, runs one simulation and checks accessibility with axe-core at desktop and phone widths.

## What I got wrong, and what changed

- **Unpriced unserved travel would show a false saving.** If the smart path leaves an EV with less charge and a missed trip, and that trip is not priced, the action looks cheaper than it is. Unserved travel is now valued at the public rate.
- **A fleet-wide eligibility check rejected the action outright.** One ineligible EV could veto the action for everyone. Screening EV by EV fixed it, and price-optimised smart charging later replaced the screen altogether.
- **Lower charging power raised home import.** Cutting home charging power from 7.0 to 3.6 kW raised study-week home import. The cause was a start-up artefact: a low opening SoC meant the refill spilled into the reported week. The fix is the settled start, and a test now checks the direction of that effect.
- **The top-up threshold removed low plug-ins.** At a 20% top-up threshold no EV reached home below 20%, against CNZ's roughly 3% of plug-ins below 10%. I lowered the default to 10% and list the remaining gap as a known limitation rather than tuning it away.
- **Smart charging herds the fleet onto one cheap half-hour.** Every smart EV ranks the same price path, so many charge together in the cheapest slot. This is real behaviour of naive price-following, so the model shows it rather than hiding it, and the Limits page explains what it does to the uncertainty bands.
- **A binary "not recovered" flag was a false alarm.** It fired when one EV missed one half-hour. It is now a magnitude (unrecovered kWh as a share of weekly import) with a material threshold.
- **Plans crammed into the study's last half-hours.** Cutting every plan window at the study end left last-evening sessions no full window, so they crowded their need into the final slots. Plans now run to the EV's real expected departure.

## What is still illustrative

Everything commercial is illustrative: the £0.79/kWh public rate, each simulated week's synthetic day-ahead, intraday and imbalance price paths and the cost components. None is a real tariff, market forecast, settlement figure or real cash. The six archetypes, the variation around them, the timing spread and the weather sensitivity are stated assumptions (`archetype-assumptions.md`). Only the price shape has been checked against public data (Elexon), and the CNZ report is used for comparison and for weekend plug-in timing.
