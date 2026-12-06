# Deploy on Streamlit Community Cloud

The app is ready for Streamlit Community Cloud's free tier (about 2.7 GB of memory). It needs no secrets and no environment variables: the run caps are on by default (one run at a time, at most 15,000 EV-weeks, which peaks at about 1.3 GB), and the saved 300 EV × 50 week run in `data/demo/default_run.pkl.gz` loads when the app starts.

What Community Cloud uses from the repository:

- `streamlit_app.py` as the entry point.
- `uv.lock` for the packages. Community Cloud uses the first dependency file it finds, in the order `uv.lock`, `Pipfile`, `environment.yml`, `requirements.txt`, `pyproject.toml`, so `uv.lock` wins. `requirements.txt` is exported from it and pins the same versions, as a fallback. If the host installs only the dependencies and not this package, `streamlit_app.py` puts `src/` on the import path itself.
- Python 3.12, chosen in Advanced settings (step 6). The saved run is only loaded on Python 3.12 with the pinned NumPy and pandas.
- `.streamlit/config.toml` for the theme.

## Steps

1. Make sure the GitHub repository is public (Community Cloud's free tier deploys public repositories).
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **Create app** (top right).
4. Choose **Deploy a public app from GitHub** (the "Yup, I have an app" option).
5. Fill in:
   - **Repository:** `mikemarshall01/ev-fleet-studio`
   - **Branch:** `main`
   - **Main file path:** `streamlit_app.py`
   - **App URL:** pick a subdomain, for example `ev-fleet-studio`.
6. Click **Advanced settings**, set **Python version** to **3.12**, leave Secrets empty, and click **Save**.
7. Click **Deploy**. The first build installs the packages and takes a few minutes.
8. When the app opens, check that the run bar reads **Showing Run 0 (precomputed); draft differs** and that the Overview page shows charts. "Draft differs" is expected: the saved run is 300 EVs × 50 weeks, while the draft defaults are 1,000 EVs × 100 weeks.

## After deploying

- Every push to `main` redeploys the app.
- If you change any file in `src/ev_fleet_studio/model/`, rebuild the saved run before pushing, or the app opens empty until someone clicks Run:

  ```bash
  uv run python scripts/build_demo_run.py --vehicles 300 --weeks 50
  ```

- If you change dependencies, update `uv.lock` and then re-export `requirements.txt`:

  ```bash
  uv export --frozen --no-dev --no-hashes --format requirements-txt -o requirements.txt
  ```

- Free apps go to sleep after a few days without visitors. The next visitor sees a "wake up" button, and the app is back in under a minute.
