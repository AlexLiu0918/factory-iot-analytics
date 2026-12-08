from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from processor.anomalies import SensorState, is_energy_spike, is_overheat, update_ewma

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "data" / "sample" / "sensor_events.csv"
ALERTS = ROOT / "data" / "alerts.jsonl"
METRICS = ROOT / "data" / "metrics.parquet"


def process_events(events: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    events = events.sort_values("event_time_utc").copy()
    events["event_time_utc"] = pd.to_datetime(events["event_time_utc"], utc=True)

    state: dict[str, SensorState] = {}
    alerts: list[dict] = []
    metric_rows = []

    for row in events.itertuples(index=False):
        machine = row.machine_id
        prev = state.get(machine)
        prev_energy = None if prev is None else prev.ewma_energy
        ewma_temp = update_ewma(None if prev is None else prev.ewma_temp, row.temp_c)
        ewma_energy = update_ewma(prev_energy, row.energy_kw)
        state[machine] = SensorState(
            ewma_temp=ewma_temp,
            ewma_energy=ewma_energy,
            count=(0 if prev is None else prev.count) + 1,
        )

        reasons = []
        if is_overheat(row.temp_c):
            reasons.append("overheat")
        if prev_energy is not None and is_energy_spike(row.energy_kw, prev_energy):
            reasons.append("energy_spike")

        if reasons:
            alerts.append(
                {
                    "machine_id": machine,
                    "event_time_utc": row.event_time_utc.isoformat(),
                    "temp_c": row.temp_c,
                    "energy_kw": row.energy_kw,
                    "reasons": reasons,
                }
            )

        metric_rows.append(
            {
                "machine_id": machine,
                "event_time_utc": row.event_time_utc,
                "temp_c": row.temp_c,
                "energy_kw": row.energy_kw,
                "ewma_temp": ewma_temp,
                "ewma_energy": ewma_energy,
            }
        )

    return pd.DataFrame(metric_rows), alerts


def main() -> None:
    events = pd.read_csv(EVENTS)
    metrics, alerts = process_events(events)
    ALERTS.parent.mkdir(parents=True, exist_ok=True)
    metrics.to_parquet(METRICS, index=False)
    with ALERTS.open("w", encoding="utf-8") as handle:
        for alert in alerts:
            handle.write(json.dumps(alert) + "\n")
    print(f"Processed {len(events)} events; raised {len(alerts)} alerts.")


if __name__ == "__main__":
    main()
