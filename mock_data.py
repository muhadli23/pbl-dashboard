import numpy as np
import pandas as pd


def load_mock(n=360, seed=0):
    """Generate a synthetic 1-hour IAQ session sampled every 10 seconds."""
    rng = np.random.default_rng(seed)
    occ = np.zeros(n)
    occ[60:240] = 1  # Simulate occupancy during the middle of the session
    dv = np.zeros(n)
    for k in range(1, n):
        dv[k] = max(0.0, dv[k - 1] + (1.5 if occ[k] else -1.0) + rng.normal(0, 0.3))
    t = pd.date_range("2026-12-20 09:00", periods=n, freq="10s")
    return pd.DataFrame({
        "time": t,
        "activity": occ * rng.uniform(0.5, 1.0, n),
        "dv_true": dv,
    })
