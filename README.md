# Indoor Air Quality (IAQ) Dashboard - Wi-Fi CSI + CO₂

Streamlit dashboard built by the Telkom University team for our joint Project-Based Learning (PBL) collaboration with Ritsumeikan University and Universitas Dinamika.

This repository covers Telkom University's scope: the Streamlit interface, Replay Mode, Plan A / Plan B mode toggle, and integration points for Ritsumeikan's datasets and Dinamika's trained models.

## Current status and features

- Data loading runs out of the box with synthetic mock data (`mock_data.py`), reads `.csv` files placed in `data/`, or accepts a CSV uploaded directly in the sidebar.
- Replay Mode streams rows step by step at 1-second intervals via `@st.fragment(run_every=1)`, with controls for Auto-replay, a Jump-to-row slider, and a Restart replay button.
- The Plan A / Plan B radio switches between `Plan A: Fused Sensors` and `Plan B: Wi-Fi Virtual Sensor` (ready to route to separate inference models).
- The main view shows the IAQ status banner (`Fresh`, `Moderate`, `Poor`), simulated timestamp, CSI activity value, current vs. +15 minute delta-V metric, actual delta-V trend chart, and +15 minute forecast chart.

### Placeholders awaiting team inputs

- `THRESH = (50, 150)` mV in `app.py` (to be finalized with Dinamika).
- `predict()` in `app.py` currently uses a simple linear extrapolation over the last 6 steps for both Plan A and Plan B until Dinamika's models are integrated.
- The Ablation Study table at the bottom of the page contains placeholder dashes (`-`) awaiting Dinamika's evaluation metrics.

## Quick start

### Prerequisites

- Python 3.10 or newer
- `pip` and `git`

### 1. Clone the repository

```bash
git clone https://github.com/muhadli23/pbl-dashboard.git
cd pbl-dashboard
```

### 2. Create a virtual environment and install dependencies

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Run the dashboard

```bash
streamlit run app.py
```

Streamlit opens the dashboard automatically in your browser (typically at `http://localhost:8501`).

## How to use the dashboard

All controls live in the left sidebar.

### Data source

- Leave `Mock Data` selected to preview a 1-hour synthetic session (360 rows at 10-second intervals).
- Pick any `.csv` file saved inside `data/` from the `Select dataset` dropdown.
- Upload a local `.csv` file through `Upload CSV (optional)` to test it without copying it into `data/`. Uploading a file overrides the dropdown until you clear it.

### Controls

- Use `Mode` to switch between `Plan A: Fused Sensors` and `Plan B: Wi-Fi Virtual Sensor`.
- Toggle `Auto-replay` to pause or resume live playback.
- Drag `Jump to row` to inspect any timestamp index in the loaded session.
- Click `Restart replay` to return to the start of the session.

## CSV data format and integration guide

### Expected CSV columns

`data_loader.py` expects CSV files with these three columns:

| Column | Type | Description |
| --- | --- | --- |
| `time` | ISO timestamp string | Sample timestamp parseable by `pandas.to_datetime` (e.g., `2026-12-20 09:00:00`). |
| `activity` | float | Wi-Fi CSI activity indicator (e.g., `0.0` to `1.0`). |
| `dv_true` | float | Sensor voltage change (delta-V in mV). |

Example CSV:

```csv
time,activity,dv_true
2026-12-20 09:00:00,0.00,0.0
2026-12-20 09:00:10,0.62,1.4
2026-12-20 09:00:20,0.78,3.1
```

Notes for testing:
- Rows are sorted automatically by `time` after loading.
- The current placeholder forecast assumes 10-second sampling intervals (90 steps = 15 minutes). If the real dataset uses a different sampling rate, we will adjust `freq` and the step multiplier in `app.py`.

### Where to integrate changes

- For Ritsumeikan (dataset schema), update `REQUIRED_COLS` and parsing logic in `data_loader.py` if the exported sensor or CSI CSV uses different column names or extra features.
- For Dinamika (models, thresholds, and evaluation results):
  - Update `THRESH` in `app.py` with the final IAQ classification thresholds.
  - Replace the linear trend logic in `predict(hist, mode)` in `app.py` with the trained Plan A and Plan B inference calls.
  - Populate `ablation_df` at the bottom of `app.py` with the final `Accuracy`, `F1`, `MAE`, and `RMSE` results.

## Repository structure

```text
.
├── app.py              # Main Streamlit dashboard, Replay Mode, Plan A/B toggle, charts
├── data_loader.py      # CSV discovery, loading, and column validation
├── mock_data.py        # Synthetic 1-hour IAQ dataset generator
├── data/               # Drop local .csv datasets here so they appear in the sidebar dropdown
├── requirements.txt    # Python package dependencies
├── .gitignore          # Ignored local/cache files
└── README.md           # Setup, usage, and integration guide
```

## Feedback requested from Ritsumeikan and Dinamika

Please run the dashboard locally and share suggestions via GitHub Issues, Pull Requests, or our group chat.

- From Ritsumeikan: confirm the exact column names, timestamp format, and sampling interval of the real Wi-Fi CSI + CO₂ recordings.
- From Dinamika: share the input features needed by Plan A and Plan B models, final mV thresholds for `Fresh`, `Moderate`, and `Poor`, and the exact rows and columns needed in the Ablation Study table.
- From everyone: suggest any additional charts, controls, or metrics you want displayed during the final demo.
