# The six driver archetypes

Every EV in the fleet is drawn from one of six driver archetypes. The values below are illustrative assumptions I chose so the six groups behave in clearly different, plausible ways for UK home charging. They are not fitted to fleet data and they are not taken from any dataset. This page is the one place they are written down; the code that holds them is `_COHORT_RAW_VALUES` in `src/ev_fleet_studio/model/assumptions.py`, and the two must stay in step.

| Archetype | Share | Annual miles | Battery | Efficiency | Plug-in chance per day | Target SoC | Home from | Leaves at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Typical commuter | 35% | 9,000 | 64 kWh | 3.4 mi/kWh | 0.9 | 80% | 18:00 | 07:00 |
| High-mileage smart tariff | 25% | 20,000 | 75 kWh | 3.3 mi/kWh | 1.0 | 80% | 18:00 | 07:00 |
| Infrequent charging | 15% | 9,000 | 64 kWh | 3.4 mi/kWh | 0.3 | 90% | 18:00 | 07:00 |
| Infrequent driving | 12% | 4,500 | 50 kWh | 3.6 mi/kWh | 0.7 | 80% | 17:00 | 09:00 |
| Scheduled charging | 10% | 9,000 | 64 kWh | 3.4 mi/kWh | 0.9 | 80% | 22:00 | 08:00 |
| Always plugged-in | 3% | 6,000 | 58 kWh | 3.5 mi/kWh | 1.0 | 80% | 15:00 | 14:00 |

Every EV shares one home charging power, 7 kW by default (a typical single-phase UK wallbox), editable in Edit assumptions. The shares are editable too; the other columns are read-only in the app but can be changed here in code.

## Why these numbers

- **Mileage.** A typical UK car covers somewhere between 7,000 and 10,000 miles a year, so 9,000 sits in that range for the commuter, infrequent-charging and scheduled groups. The high-mileage group (20,000 a year, about 55 miles a day) stands for people who drive for work, the drivers most likely to pick a smart EV tariff. Infrequent drivers do half the typical mileage.
- **Battery and efficiency.** 50 to 75 kWh covers most current family EVs. Bigger batteries go with heavier cars, so the high-mileage group gets the largest battery and the lowest efficiency, and the low-mileage group the smallest battery and the best efficiency.
- **Plug-in chance.** Most home chargers plug in on most evenings, so the main groups sit at 0.9 to 1.0. Infrequent chargers plug in about twice a week (0.3) and aim higher (90%) because they need more in hand between plug-ins. Infrequent drivers plug in less often (0.7) because they rarely need to.
- **Home hours.** Most groups are home around 18:00 and leave around 07:00, which matches the weekday timing in the CNZ report. Scheduled chargers start late, at 22:00, to show a group whose charging already sits overnight. Always plugged-in EVs are connected about 23 hours a day with one short trip in the afternoon.

## Reference values on the Sessions chart

Drivers ▸ Sessions marks a back-of-envelope plug-in SoC and energy per plug-in for each archetype. They are plain arithmetic on this table, not data:

- energy per plug-in = (annual miles / 365) / efficiency / plug-in chance
- plug-in SoC = target SoC − energy per plug-in / battery

They are there as a sanity check on the simulation, which works the real figures out half-hour by half-hour, and they never feed the model.

## What is public

Only two things in the model come from public sources: the CNZ report "Learning from Intelligent Octopus" (May 2022), used for plug-in timing and as comparison markers, and Elexon half-hourly price data, used once to shape the synthetic prices. Both are described in `data-and-sources.md`.
