import pandas as pd
import streamlit as st
from data_loader import list_csv_files, load_data

st.set_page_config(page_title="IAQ Dashboard", layout="wide")

THRESH = (50, 150)  # Placeholder thresholds (mV); to be finalized with Dinamika
# Map IAQ severity levels to Material icons so status is reinforced visually alongside text
STATUS_ICON = {
    "Fresh": ":material/check_circle:",
    "Moderate": ":material/warning:",
    "Poor": ":material/error:",
}


def predict(hist, mode):
    """Return IAQ class, current delta V, 15-minute forecast, and recent slope.

    Uses a simple linear trend as a placeholder until Dinamika's trained models
    for Plan A and Plan B are integrated.
    """
    dv = hist["dv_true"].iloc[-1]
    recent = hist["dv_true"].tail(6)
    slope = (recent.iloc[-1] - recent.iloc[0]) / max(len(recent) - 1, 1)
    fc = max(0.0, dv + slope * 90)  # 15-minute horizon: 90 steps at 10 s intervals
    cls = "Fresh" if dv < THRESH[0] else "Moderate" if dv < THRESH[1] else "Poor"
    return cls, dv, fc, slope


st.sidebar.header("Data source")
csv_files = list_csv_files()
uploaded = st.sidebar.file_uploader("Upload CSV (optional)", type=["csv"])
selected_source = st.sidebar.selectbox(
    "Select dataset",
    options=["Mock Data"] + csv_files,
)

active_source = uploaded if uploaded is not None else selected_source
source_key = uploaded.name if uploaded is not None else selected_source

if "df" not in st.session_state or st.session_state.get("source_key") != source_key:
    try:
        df_loaded, label = load_data(active_source)
        st.session_state.df = df_loaded
        st.session_state.source_key = source_key
        st.session_state.i = min(10, len(df_loaded) - 1)
    except Exception as e:
        st.sidebar.error(f"Failed to load CSV: {e}")
        if "df" not in st.session_state:
            st.session_state.df, _ = load_data("Mock Data")
            st.session_state.source_key = "Mock Data"
            st.session_state.i = 10


df_all = st.session_state.df
max_idx = max(1, len(df_all) - 1)
min_idx = min(10, max_idx - 1)
st.session_state.i = min(max(st.session_state.i, min_idx), max_idx)

st.sidebar.header("Controls")
mode = st.sidebar.radio("Mode", ["Plan A: Fused Sensors", "Plan B: Wi-Fi Virtual Sensor"])
st.sidebar.caption(
    "Placeholder mode: Plan A and Plan B currently use the same linear forecast until Dinamika's models are integrated."
)
playing = st.sidebar.toggle("Auto-replay", value=True)


def set_replay_pos():
    st.session_state.i = st.session_state.slider_pos


st.sidebar.slider(
    "Jump to row",
    min_value=min_idx,
    max_value=max_idx,
    value=st.session_state.i,
    key="slider_pos",
    on_change=set_replay_pos,
)

if st.sidebar.button("Restart replay"):
    st.session_state.i = min_idx


@st.fragment(run_every=1)
def live():
    df, i = st.session_state.df, st.session_state.i
    hist = df.iloc[: i + 1]
    cls, dv, fc, slope = predict(hist, mode)

    status_body = f"{cls} ({mode})"
    if cls == "Fresh":
        st.success(status_body, title="IAQ status", icon=STATUS_ICON[cls])
    elif cls == "Moderate":
        st.warning(status_body, title="IAQ status", icon=STATUS_ICON[cls])
    else:
        st.error(status_body, title="IAQ status", icon=STATUS_ICON[cls])

    c1, c2, c3 = st.columns(3)
    c1.metric("Simulated time", hist["time"].iloc[-1].strftime("%H:%M:%S"))
    c2.metric("Activity (CSI)", f"{hist['activity'].iloc[-1]:.2f}")
    c3.metric("ΔV now → +15 min", f"{dv:.0f} → {fc:.0f} mV")

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Actual ΔV")
        st.line_chart(
            hist.set_index("time")[["dv_true"]],
            alt="Actual voltage change (delta V) over simulated time",
        )

    with col_b:
        st.subheader("ΔV forecast (+15 min)")
        last_time = hist["time"].iloc[-1]
        future_times = pd.date_range(last_time, periods=91, freq="10s")
        future_vals = [max(0.0, dv + slope * step) for step in range(91)]
        df_fc = pd.DataFrame(
            {"time": future_times, "Forecast": future_vals}
        ).set_index("time")
        df_actual_tail = hist.tail(30).set_index("time")[["dv_true"]].rename(
            columns={"dv_true": "Actual"}
        )
        chart_fc = pd.concat([df_actual_tail, df_fc])
        st.line_chart(
            chart_fc,
            alt="Recent actual delta V followed by 15-minute linear forecast",
        )

    if playing:
        st.session_state.i = min(i + 1, len(df) - 1)


st.title("Indoor Air Quality - Wi-Fi CSI + CO₂")
live()

st.divider()
st.subheader("Ablation study (placeholder, awaiting Dinamika results)")
ablation_df = pd.DataFrame(
    {
        "Model": [
            "Model 1 (Baseline)",
            "Model 2",
            "Model 3",
            "Model 4",
            "Model 5 (Proposed)",
        ],
        "Accuracy": ["-", "-", "-", "-", "-"],
        "F1": ["-", "-", "-", "-", "-"],
        "MAE": ["-", "-", "-", "-", "-"],
        "RMSE": ["-", "-", "-", "-", "-"],
    }
)
st.dataframe(
    ablation_df,
    width="stretch",
    hide_index=True,
    alt="Ablation study model comparison table awaiting Dinamika results",
)
