from processor.anomalies import is_energy_spike, is_overheat, update_ewma
from processor.run import process_events
import pandas as pd


def test_overheat_threshold():
    assert is_overheat(90)
    assert not is_overheat(70)


def test_energy_spike_vs_ewma():
    assert is_energy_spike(40, 10)
    assert not is_energy_spike(11, 10)


def test_ewma_moves_toward_latest():
    assert update_ewma(10, 20, alpha=0.5) == 15


def test_process_events_raises_overheat_and_spike():
    events = pd.read_csv("data/sample/sensor_events.csv")
    metrics, alerts = process_events(events)
    reasons = {tuple(a["reasons"]) for a in alerts}
    assert ("overheat",) in reasons or any("overheat" in a["reasons"] for a in alerts)
    assert any("energy_spike" in a["reasons"] for a in alerts)
    assert len(metrics) == len(events)
