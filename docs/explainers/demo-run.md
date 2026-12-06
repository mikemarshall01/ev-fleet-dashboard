# The precomputed run

A full run takes a minute or more, so the app opens on a result saved earlier. It appears as **Run 0 · precomputed**: the run bar's identity line shows its size, and the evidence badge's tooltip says it was saved earlier and loaded when the app opened. Loading a saved result is not a run. The model runs only when someone clicks Run simulation, and that run becomes Run 1. Run 0 stays in the history for Compare like any kept run, and shows as stale when the draft differs from it (including after midnight, when the study start date moves on).

The saved run is at the hosted size, 300 EVs × 50 simulated weeks, so it fits the default run cap and stays small enough to keep in the repository (`data/demo/default_run.pkl.gz`, about 40 MB compressed). The app labels it by how it differs from the defaults, for example "Fleet size 1000 → 300 EVs".

## Rebuild it

```bash
uv run python scripts/build_demo_run.py --vehicles 300 --weeks 50
```

This runs the smart charging model at every other assumption's default, starting today (London), and writes `data/demo/default_run.pkl.gz`. It takes about a minute and a half and peaks at about 1.3 GB. Leave out `--vehicles` and `--weeks` for a full 1,000 EVs × 100 weeks run (a much larger file, for local use only).

## When the app ignores the file

The file starts with a small stamp: a hash of the model source (`src/ev_fleet_studio/model/*.py`), the Python (major.minor), NumPy and pandas versions, the package version, the Git commit, a hash of the run's settings, the creation time and the build time. The app loads the result only when the model-source hash and the library versions match the running code. Any model change therefore makes the file stale; the app then opens on the ordinary "Nothing to show yet" state with no error, until the file is rebuilt. Changes to the dashboard alone keep it valid.

I chose a pickle of the frozen `ForecastResult` because it round-trips every field exactly with no per-field code. Pickle is only reliable between the same library versions (pinned by `uv.lock` and `requirements.txt`), which is why the stamp checks them. The file is written only by the script above; never load one from elsewhere. The server loads it once and every visitor's session shares that copy read-only.

## Usage logging

When the host sets `EVFS_USAGE_LOG=1`, the app can log anonymous page views and runs (which pages and lenses were opened, whether a run or download happened, how long a session lasted) with no IP address or other personal data (`src/ev_fleet_studio/ui/usage_log.py`). It stays off, and silent, everywhere else.
