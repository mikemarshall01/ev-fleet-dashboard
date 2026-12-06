### Build notes

#### What assumptions did I make?

The six driver archetypes are my own illustrative assumptions: their shares, annual mileage, battery sizes, plug-in habits and home hours. The table and the reasoning for each number are in `docs/explainers/archetype-assumptions.md`. Everything else about how a driver behaves day to day is an assumption too, and I've labelled it that way everywhere it shows up.

The biggest one: a plug-in or plug-out time is evidence the car was connected, not proof of how long the driver was away. So I don't treat those clocks as journey length. Instead I simulate a trip each day (or not), debit the energy it uses, and let plug-in state and battery level fall out of that. Arrival state of charge is an output of the simulation, never an input.

There is no real market data in the app, so any price or cost I show is illustrative: a synthetic price path I generate myself, shaped once against public Elexon data, and a public-charging rate of £0.79/kWh that's editable, not a quoted tariff. I don't add these into a single "cash" total, because nothing here is a real bill or settlement. The study runs for a fixed seven days in UTC half-hours, anchored to London noon, noon to noon, so a clock change partway through doesn't quietly shorten or stretch the week.

#### What I spent time on, and what I left out

I spent most of my time on getting the physics right: one battery, one charger, one route of action per car per half-hour, energy that actually balances, and a state of charge that never goes below zero or above full. That felt like the part most likely to be wrong in a way that wouldn't show up unless I checked carefully, so I built tests that check conservation and plausible bounds rather than trusting the output because it looked reasonable on a chart.

One thing I got wrong the first time and had to fix: if a car ends up with less charge and a missed trip compared with normal charging, and I don't put a value on that missed trip, the model can make an action look like a saving when it actually just left the driver short. I now price that missed travel the same way as any other energy the driver would have to buy back, so the numbers don't lie by omission. Later I dropped stranding altogether: a car that would run low now tops up at a public charger first, so no trip is missed. The pricing stays in as a check.

What I left out, deliberately: frequency response, capacity market payments, vehicle-to-grid and real geography or eligibility rules. I started with a blunter idea, a single import cap at one time of day, but that only asks whether one half-hour can be deferred. It doesn't say how much charging can be moved, when, or with what confidence, which is the real question. So each EV now plans its own charging session at plug-in, filling the cheapest forecast half-hours before it expects to leave, and the trading, supplier and household views all build on that one plan.

#### How I designed it for its end use

I built this to answer questions, not just show numbers. Anyone should be able to ask "what if" and see the answer in a minute or two. So any assumption can be changed and run again, and Compare puts the two runs side by side on the same random weeks, so the difference is only the change you made. Each page answers one question with one main chart, and the working behind every number is one click away. A default run is saved in advance, so the app opens straight away. The outputs are shaped for the people who would use them: drivers, suppliers, charger makers, carmakers and fleets.

Some of the main choices:

- Six driver types with their own battery size, mileage and plug-in habits.
- A trip and a plug-in for every car, every day. Battery level is an output, never an input.
- The battery balances half-hour by half-hour, and never goes below 0% or above 100%.
- A car that would run flat tops up at a public charger first, so no trip is ever missed.
- Colder or hotter days make driving a bit less efficient, the way real cars behave.
- Each simulated week gets its own made-up wholesale price, loosely shaped on real GB price patterns.
- The smart charger fills the cheapest hours before a car is due to leave, not a fixed time of day.
- A trading desk, a supplier and a household view all read the same plan, so their numbers agree.
- Firm MW allows for chargers responding late or not at all, and is checked against weeks held out of its own forecast.

I kept the model and the display strictly separate: Python does every calculation, and the dashboard only reads and draws what Python worked out. That means what's on screen is what the simulation actually produced.

The explainer below has the rest of what went into it.
