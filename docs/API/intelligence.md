# Anomaly Detection and Explainability API (Member 6)

## Anomaly detection

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/intelligence/status` | methods, SHAP availability, saved model count |
| POST | `/api/intelligence/anomalies` | flag unusual records and explain each one |
| POST | `/api/intelligence/anomalies/compare` | Isolation Forest vs Local Outlier Factor |
| POST | `/api/intelligence/anomalies/evaluate` | score both against injected labelled anomalies |

```bash
curl -X POST http://127.0.0.1:8000/api/intelligence/anomalies \
  -F "file=@datasets/supply_chain/supply_chain_shipments.csv" \
  -F "method=isolation_forest" -F "contamination=0.05"
```

```json
{
  "method": "isolation_forest",
  "flagged_count": 6,
  "flagged_pct": 5.0,
  "records": [
    {
      "row": 96,
      "score": 0.71,
      "reasons": ["Delivery_Days = 9.000 is 3.6 standard deviations above the column mean (3.200)"],
      "values": {"Distance_KM": 553.0, "Quantity": 154.0}
    }
  ],
  "detection_ms": 42.1,
  "summary": "Isolation Forest flagged 6 of 120 records (5.0%) as unusual."
}
```

`method` is `isolation_forest` or `lof`. `contamination` must be in `(0, 0.5]`.
`columns` is an optional JSON array of numeric columns to restrict the analysis to.
Row numbers are positions in the uploaded file, starting at 0.

## Explainability

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/intelligence/explain/global` | which features drive a saved model |
| POST | `/api/intelligence/explain/prediction` | why one record got its prediction |

```bash
curl -X POST http://127.0.0.1:8000/api/intelligence/explain/global \
  -F "model_id=<32-character id from /api/ml/models>"
```

```bash
curl -X POST http://127.0.0.1:8000/api/intelligence/explain/prediction \
  -F "model_id=<model id>" \
  -F 'record={"Region": "North", "Carrier": "Delhivery", "Transport_Mode": "Road", "Distance_KM": 553, "Quantity": 154, "Unit_Cost": 45.93, "Freight_Cost": 1593.85}'
```

SHAP is used when it is installed and the model is a tree ensemble or a linear
model (`method: "shap"`). Without SHAP the response falls back to the model's own
feature importances or coefficients (`method: "approximate"`), and the
explanation text says the attribution is approximate. Forecasting models (a
moving-average baseline) are not explainable through this API and return `400`.
