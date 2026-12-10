"""Anomalies and model explanations page (Member 6).

Two tabs: anomaly detection over a dataset (Isolation Forest or Local Outlier
Factor, with the reason each record was flagged) and model explanations for a
model trained on the Machine Learning page (global feature importance and the
reasoning behind a single prediction).
"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from modules.ai.anomaly_detection import (
    METHODS,
    METHOD_LABELS,
    compare_methods,
    detect_anomalies,
    evaluate_with_synthetic_anomalies,
    numeric_columns,
)
from modules.ai.explainability import explain_prediction, global_importance, shap_available
from modules.machine_learning.engine import STORE, default_config, load

ROOT = Path(__file__).resolve().parent.parent

SAMPLE_DATASETS = {
    "Retail": "datasets/retail/sample_sales.csv",
    "Finance": "datasets/finance/financial_transactions.csv",
    "Inventory": "datasets/inventory/inventory_management.csv",
    "Supply Chain": "datasets/supply_chain/supply_chain_shipments.csv",
}


def load_data() -> pd.DataFrame:
    choice = st.selectbox("Dataset", ["Upload my own CSV"] + list(SAMPLE_DATASETS))
    if choice == "Upload my own CSV":
        uploaded = st.file_uploader("Upload a CSV file", type=["csv"])
        if uploaded is None:
            st.info("Upload a CSV, or pick one of the sample datasets above.")
            st.stop()
        return pd.read_csv(uploaded)
    return pd.read_csv(ROOT / SAMPLE_DATASETS[choice])


def anomaly_tab() -> None:
    frame = load_data()
    numeric = numeric_columns(frame)

    left, middle, right = st.columns(3)
    method = left.selectbox(
        "Method", list(METHODS), format_func=lambda m: METHOD_LABELS[m]
    )
    contamination = middle.slider("Expected share of anomalies", 0.01, 0.30, 0.05, 0.01)
    top_n = right.number_input("Records to show", 1, 100, 20)

    picked = st.multiselect("Columns to analyse", numeric, default=numeric)

    if st.button("Detect anomalies", type="primary"):
        try:
            result = detect_anomalies(
                frame, method=method, contamination=contamination,
                columns=picked or None, top_n=int(top_n),
            )
        except ValueError as exc:
            st.error(str(exc))
        else:
            st.success(result["summary"])
            st.caption(f"Scored in {result['detection_ms']} ms over {len(result['columns'])} numeric columns.")
            rows = [
                {
                    "row": record["row"],
                    "score": round(record["score"], 4),
                    "why": " · ".join(record["reasons"]),
                }
                for record in result["records"]
            ]
            if rows:
                st.dataframe(pd.DataFrame(rows), use_container_width=True)
                st.caption("Row numbers are positions in the uploaded file, starting at 0.")
                st.dataframe(
                    frame.iloc[[record["row"] for record in result["records"]]],
                    use_container_width=True,
                )
            else:
                st.info("No records were flagged at this contamination level.")

    with st.expander("Compare both methods"):
        if st.button("Compare Isolation Forest and LOF"):
            try:
                comparison = compare_methods(frame, contamination=contamination, columns=picked or None)
            except ValueError as exc:
                st.error(str(exc))
            else:
                st.dataframe(
                    pd.DataFrame(
                        [
                            {
                                "method": item["label"],
                                "flagged": item["flagged_count"],
                                "flagged %": item["flagged_pct"],
                                "ms": item["detection_ms"],
                            }
                            for item in comparison["methods"].values()
                        ]
                    ),
                    use_container_width=True,
                )
                st.write(f"Agreed on {len(comparison['agreed_rows'])} records.")

    with st.expander("Experiment 4: score against injected anomalies"):
        st.caption(
            "Pushes a random 5% of rows far off the mean, then measures how many of "
            "those injected outliers each method catches."
        )
        if st.button("Run anomaly evaluation"):
            try:
                evaluation = evaluate_with_synthetic_anomalies(frame, contamination=contamination, columns=picked or None)
            except ValueError as exc:
                st.error(str(exc))
            else:
                st.dataframe(
                    pd.DataFrame(
                        [
                            {
                                "method": item["label"],
                                "precision": item["precision"],
                                "recall": item["recall"],
                                "f1": item["f1"],
                                "ms": item["detection_ms"],
                            }
                            for item in evaluation["methods"].values()
                        ]
                    ),
                    use_container_width=True,
                )
                st.caption(
                    f"{evaluation['injected_anomalies']} labelled anomalies injected "
                    f"into {evaluation['rows']} rows via column {evaluation['injected_column']}."
                )


def explanation_tab() -> None:
    if not STORE.exists() or not list(STORE.glob("*.joblib")):
        st.info(
            "No trained model yet. Train one on the Machine Learning page, then come back "
            "to see which features drive it."
        )
        return

    st.caption("SHAP available: " + ("yes" if shap_available() else "no, using model importances"))

    models = []
    for path in sorted(STORE.glob("*.joblib")):
        try:
            stored = load(path.stem)
        except Exception:
            continue
        report = stored["report"]
        models.append((path.stem, report))
    if not models:
        st.warning("Saved models could not be read.")
        return

    labels = {
        f"{report['task']} · {report['best_model']} · {model_id[:8]}": (model_id, report)
        for model_id, report in models
    }
    picked = st.selectbox("Model", list(labels))
    model_id, report = labels[picked]

    try:
        frame, _, _ = default_config(report["task"])
        features = frame[report["features"]]
    except Exception as exc:
        st.error(f"Could not load the default dataset for this model: {exc}")
        return

    if st.button("Explain the model", type="primary"):
        try:
            importance = global_importance(load(model_id)["model"], features)
        except ValueError as exc:
            st.error(str(exc))
        else:
            st.write(importance["explanation"])
            table = pd.DataFrame(importance["top"])
            st.bar_chart(table.set_index("feature")[["share"]])
            st.dataframe(table, use_container_width=True)

    st.divider()
    st.subheader("Why one prediction?")
    st.caption("Edit the record and explain it. Start from the first row of the dataset.")
    default_record = features.iloc[0].to_dict()
    raw = st.text_area("Record (JSON)", value=json.dumps(default_record, default=str, indent=2), height=180)
    if st.button("Explain this prediction"):
        try:
            record = json.loads(raw)
        except json.JSONDecodeError:
            st.error("That is not valid JSON.")
        else:
            try:
                explained = explain_prediction(load(model_id)["model"], record)
            except (ValueError, KeyError) as exc:
                st.error(str(exc))
            else:
                st.success(explained["explanation"])
                st.dataframe(pd.DataFrame(explained["contributions"]), use_container_width=True)


def main() -> None:
    st.title("🔎 Anomalies and Explanations")
    st.caption("Find unusual business records, and see why a model predicts what it predicts.")
    anomalies, explanations = st.tabs(["Anomaly detection", "Model explanations"])
    with anomalies:
        anomaly_tab()
    with explanations:
        explanation_tab()


main()
