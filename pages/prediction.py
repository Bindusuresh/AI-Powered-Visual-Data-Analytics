
import os
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

import pandas as pd
import streamlit as st


# --------------------------------------------------
# FASTAPI CONNECTION
# --------------------------------------------------

API_URL = os.getenv(
    "ML_API_URL",
    "http://127.0.0.1:8000/api/ml"
).rstrip("/")


def api_request(path, payload=None):
    data = None

    if payload is not None:
        data = json.dumps(payload, allow_nan=False).encode("utf-8")

    request = Request(
        API_URL + path,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST" if payload is not None else "GET"
    )

    try:
        with urlopen(request, timeout=300) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as error:
        message = error.read().decode("utf-8")
        raise RuntimeError(message) from error


# --------------------------------------------------
# ML TASK INFORMATION
# --------------------------------------------------

TASKS = {
    "Regression": {
        "key": "regression",
        "dataset": "Supply Chain Shipments",
        "description": "Predict numerical business outcomes such as shipment delays."
    },
    "Classification": {
        "key": "classification",
        "dataset": "Finance Transactions",
        "description": "Classify transactions based on their risk flags."
    },
    "Clustering": {
        "key": "clustering",
        "dataset": "Retail Sales",
        "description": "Discover patterns and segments in retail transactions."
    },
    "Forecasting": {
        "key": "forecasting",
        "dataset": "Inventory Stock",
        "description": "Forecast future inventory demand using historical data."
    }
}


# --------------------------------------------------
# MODEL EVALUATION
# --------------------------------------------------

def render_evaluation(model,key_prefix):

    st.subheader("Model Performance")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Best Algorithm",
        model.get("best_model", "N/A")
    )

    col2.metric(
        "Training Samples",
        model.get("train_rows", 0)
    )

    col3.metric(
        "Testing Samples",
        model.get("test_rows", 0)
    )

    comparison = model.get("comparison", [])

    if not comparison:
        return

    rows = []

    for item in comparison:
        row = {
            "Algorithm": item["algorithm"],
            **item.get("metrics", {}),
            "Prediction Time (ms)":
                item.get("prediction_seconds", 0) * 1000
        }

        rows.append(row)

    results = pd.DataFrame(rows)

    st.subheader("Algorithm Comparison")

    st.dataframe(
        results.round(4),
        use_container_width=True
    )

    metric_options = [
        column for column in results.columns
        if column != "Algorithm"
    ]

    if metric_options:

        metric = st.selectbox(
            "Select comparison metric",
            metric_options,
            key=f"{key_prefix}_comparison_metric"
        )

        st.bar_chart(
            results.set_index("Algorithm")[[metric]]
        )

    st.download_button(
        "Download Evaluation Results",
        results.to_csv(index=False),
        file_name="ml_evaluation.csv",
        mime="text/csv",
         key=f"{key_prefix}_download"
    )


# --------------------------------------------------
# MODEL TRAINING
# --------------------------------------------------

def render_training():

    task_name = st.selectbox(
        "Select Machine Learning Technique",
        list(TASKS.keys())
    )

    task = TASKS[task_name]

    st.info(task["description"])

    source = st.radio(
        "Dataset Source",
        [
            "Built-in Business Dataset",
            "Workspace Uploaded Dataset",
            "Upload Custom CSV"
        ],
        horizontal=True
    )

    payload = {"task": task["key"]}
    ready = True

    if source == "Built-in Business Dataset":

        st.success(
            f"Selected dataset: {task['dataset']}"
        )

    else:

        df = None

        if source == "Workspace Uploaded Dataset":

            df = st.session_state.get("uploaded_df")

            if df is None:
                st.warning(
                    "No workspace dataset found. "
                    "Upload a custom CSV instead."
                )

        else:

            file = st.file_uploader(
                "Upload training dataset",
                type=["csv"],
                key="ml_custom_csv"
            )

            if file is not None:
                try:
                    df = pd.read_csv(file)
                except Exception as error:
                    st.error(str(error))

        if df is None or df.empty:
            ready = False

        else:

            df = df.copy()
            df.columns = df.columns.astype(str)

            st.dataframe(
                df.head(10),
                use_container_width=True
            )

            columns = list(df.columns)

            st.caption(
                f"{len(df)} rows | {len(columns)} columns"
            )

            target = None

            if task["key"] != "clustering":
                target_options = columns
                if task["key"] in ["regression", "forecasting"]:
                    target_options = [
                        col for col in columns
                        if pd.api.types.is_numeric_dtype(df[col])
                        ]
                if not target_options:
                    st.error("No suitable target columns found.")
                    return
                target = st.selectbox(
                    "Target Column",
                    target_options
                    )
                payload["target"] = target

            if task["key"] == "forecasting":

                date_options = [
                    column for column in columns
                    if column != target
                ]

                if not date_options:
                    st.warning("A separate date column is required.")
                    ready = False

                else:
                    date_column = st.selectbox(
                        "Date / Time Column",
                        date_options
                    )

                    payload["date_column"] = date_column
                    payload["features"] = [date_column]

            else:

                feature_options = [
                    column for column in columns
                    if column != target
                ]

                if task["key"] == "clustering":

                    feature_options = [
                        column for column in feature_options
                        if pd.api.types.is_numeric_dtype(df[column])
                    ]

                features = st.multiselect(
                    "Input Features",
                    feature_options,
                    default=[]
                )

                payload["features"] = features

                if not features:
                    ready = False
                    st.warning("Select at least one input feature.")

            payload["records"] = json.loads(
                df.to_json(
                    orient="records",
                    date_format="iso"
                )
            )

    if st.button(
        "Train and Compare Models",
        type="primary",
        disabled=not ready,
        use_container_width=True
    ):

        try:

            with st.spinner(
                "Training models and evaluating performance..."
            ):

                model = api_request("/train", payload)

            st.session_state["ml_latest_model"] = model

            st.success("Model training completed successfully!")

        except Exception as error:

            st.error(f"Training failed: {error}")

    model = st.session_state.get("ml_latest_model")

    if model and model.get("task") == task["key"]:

        st.divider()
        render_evaluation(model,"training")


# --------------------------------------------------
# SAMPLE PREDICTION INPUTS
# --------------------------------------------------

SAMPLE_RECORDS = {
    "regression": {
        "supplier": "Supplier A",
        "carrier": "DHL",
        "transport_mode": "Road",
        "origin": "Chennai",
        "destination": "Mumbai",
        "product_category": "Electronics",
        "quantity": 150,
        "weight_kg": 250,
        "distance_km": 1200,
        "planned_lead_time_days": 5
    },
    "classification": {
        "hour": 23,
        "department": "Finance",
        "transaction_type": "Expense",
        "category": "Travel",
        "amount": 85000,
        "budget": 50000,
        "payment_mode": "Card"
    },
    "clustering": {
        "sales": 15000,
        "profit": 3000,
        "quantity": 10,
        "discount": 0.1
    }
}


# --------------------------------------------------
# SAVED MODELS
# --------------------------------------------------

def get_saved_models():

    models = api_request("/models")

    if isinstance(models, dict):
        return models.get("value", models.get("models", []))

    return models


def select_saved_model(key):

    try:
        models = get_saved_models()

    except Exception as error:
        st.error(f"Unable to load models: {error}")
        return None

    if not models:
        st.warning("No trained models available.")
        return None

    model_map = {
        model["model_id"]: model
        for model in models
    }

    selected_id = st.selectbox(
        "Select Trained Model",
        list(model_map.keys()),
        format_func=lambda model_id: (
            f"{model_map[model_id]['task'].title()} | "
            f"{model_map[model_id]['best_model']} | "
            f"{model_id[:8]}"
        ),
        key=key
    )

    return model_map[selected_id]


# --------------------------------------------------
# PREDICTION
# --------------------------------------------------

def render_prediction():

    model = select_saved_model("ml_prediction_model")

    if model is None:
        return

    task = model["task"]

    st.caption(
        f"Algorithm: {model['best_model']}"
    )

    payload = {
        "model_id": model["model_id"],
        "records": []
    }

    if task == "forecasting":

        horizon = st.slider(
            "Forecast Periods",
            min_value=1,
            max_value=24,
            value=4
        )

        payload["horizon"] = horizon

    else:

        st.subheader("Enter Prediction Inputs")

        defaults = SAMPLE_RECORDS.get(task, {})

        st.caption(
            "Edit the illustrative sample values below "
            "to match your dataset."
        )

        record = {}

        columns = st.columns(2)

        for index, feature in enumerate(model.get("features", [])):

            default = defaults.get(feature, "")

            with columns[index % 2]:

                value = st.text_input(
                    feature.replace("_", " ").title(),
                    value=str(default),
                    key=f"ml_{model['model_id']}_{feature}"
                )

                try:
                    record[feature] = json.loads(value)
                except (ValueError, TypeError):
                    record[feature] = value

        payload["records"] = [record]

    if st.button(
        "Generate Prediction",
        type="primary",
        use_container_width=True
    ):

        try:

            with st.spinner("Generating prediction..."):

                result = api_request("/predict", payload)

            predictions = result.get("predictions", [])

            st.success("Prediction completed successfully!")

            if task == "forecasting":

                forecast = pd.DataFrame({
                    "Period": range(1, len(predictions) + 1),
                    "Forecast": predictions
                })

                st.line_chart(
                    forecast.set_index("Period")
                )

                st.dataframe(
                    forecast,
                    use_container_width=True
                )

            elif task == "regression" and predictions:

                st.metric(
                    "Predicted Value",
                    round(float(predictions[0]), 4)
                )

            elif task == "classification" and predictions:

                st.metric(
                    "Predicted Class",
                    str(predictions[0])
                )

            elif task == "clustering" and predictions:

                st.metric(
                    "Assigned Cluster",
                    str(predictions[0])
                )

            with st.expander("API Response"):
                st.json(result)

        except Exception as error:

            st.error(f"Prediction failed: {error}")


# --------------------------------------------------
# MODEL LIBRARY
# --------------------------------------------------

def render_model_library():

    model = select_saved_model("ml_library_model")

    if model is None:
        return

    try:

        evaluation = api_request(
            "/evaluate/" + model["model_id"]
        )

        render_evaluation(evaluation,"library")

        with st.expander("Model Metadata"):
            st.json(evaluation)

    except Exception as error:

        st.error(f"Evaluation failed: {error}")


# --------------------------------------------------
# MAIN MACHINE LEARNING PAGE
# --------------------------------------------------

def render_prediction_page():

    st.title("Machine Learning & Predictive Analytics")

    st.write(
        "Transform business data into predictions, "
        "discover hidden patterns and forecast future trends."
    )

    columns = st.columns(4)

    for column, task_name in zip(columns, TASKS):

        with column:

            st.metric(task_name, "ML")

            st.caption(
                TASKS[task_name]["dataset"]
            )

    try:

        api_request("/tasks")

        st.success("ML backend connected successfully.")

    except Exception as error:

        st.error("Unable to connect to the ML backend.")

        st.code(
            "python -m uvicorn backend.app.main:app --reload"
        )

        st.caption(str(error))

        return

    st.divider()

    train_tab, predict_tab, models_tab = st.tabs([
        "Train & Evaluate",
        "Generate Predictions",
        "Saved Models"
    ])

    with train_tab:
        render_training()

    with predict_tab:
        render_prediction()

    with models_tab:
        render_model_library()


render_prediction_page()
