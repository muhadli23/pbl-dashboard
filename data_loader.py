from pathlib import Path
import pandas as pd
from mock_data import load_mock

DATA_DIR = Path("data")
REQUIRED_COLS = {"time", "activity", "dv_true"}


def list_csv_files():
    if not DATA_DIR.exists():
        return []
    return sorted([f.name for f in DATA_DIR.glob("*.csv")])


def load_data(source):
    """Load an IAQ dataset from mock data, a local CSV in data/, or an uploaded file.

    Supported values for `source`:
    - "Mock Data": generate synthetic session data.
    - str filename (e.g., "session1.csv"): load from the data/ directory.
    - UploadedFile: file object returned by st.sidebar.file_uploader.
    """
    if source == "Mock Data":
        return load_mock(), "Mock Data"

    if isinstance(source, str):
        df = pd.read_csv(DATA_DIR / source)
        label = f"data/{source}"
    else:
        df = pd.read_csv(source)
        label = source.name

    # Validate required columns; update REQUIRED_COLS if Ritsumeikan's CSV schema differs
    missing = REQUIRED_COLS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    df["time"] = pd.to_datetime(df["time"])
    df = df.sort_values("time").reset_index(drop=True)
    return df, label
