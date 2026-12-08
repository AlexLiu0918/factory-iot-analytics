# Factory IoT Sensor Analytics

Stateful streaming pipeline for factory-floor sensors: detect overheating and abnormal energy use before equipment fails.

## Architecture

```text
Synthetic sensors
        │
        ▼
  event stream (CSV / Kafka)
        │
        ▼
 Stateful processor
  • event-time ordering
  • EWMA rolling state
  • overheat + energy-spike rules
        │
   ┌────┴─────┐
   ▼          ▼
 metrics    alerts
```

| Layer | Local | AWS mapping |
|---|---|---|
| Ingestion | CSV / Kafka | Kinesis |
| Processing | stateful Python | Managed Flink |
| Alerting | JSONL alerts | SNS / CloudWatch |

## Quick start

```bash
pip install -r requirements.txt
python -m processor.run
pytest
```

Alerts: `data/alerts.jsonl`. Window metrics: `data/metrics.parquet`.
