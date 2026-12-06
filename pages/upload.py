
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import pandas as pd

from modules.data_processing.data_loader import (
    load_dataset,
    get_dataset_info
)


def render_upload_page():

    st.title("Dataset Upload")
    st.write(
        "Upload your CSV or Excel dataset to begin "
        "data analysis and visualization."
    )

    uploaded_file = st.file_uploader(
        "Choose your dataset",
        type=["csv", "xlsx", "xls"],
        help="Supported formats: CSV, XLSX and XLS"
    )

    if uploaded_file is not None:

        try:
            df = load_dataset(uploaded_file)

            st.session_state["uploaded_df"] = df
            st.session_state["uploaded_filename"] = uploaded_file.name

            info = get_dataset_info(df)

            st.success("Dataset uploaded successfully!")

            st.subheader("Dataset Overview")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Rows", info["rows"])
            col2.metric("Total Columns", info["columns"])
            col3.metric("Missing Values", info["missing_values"])
            col4.metric("Duplicate Rows", info["duplicate_rows"])

            st.subheader("Dataset Preview")

            st.dataframe(
                df.head(10),
                use_container_width=True
            )

            st.subheader("Column Information")

            column_info = pd.DataFrame({
                "Column Name": info["column_names"],
                "Data Type": [
                    info["data_types"][col]
                    for col in info["column_names"]
                ]
            })

            st.dataframe(
                column_info,
                use_container_width=True
            )

            st.download_button(
                label="Download Uploaded Dataset",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="uploaded_dataset.csv",
                mime="text/csv"
            )

        except Exception as error:
            st.error(str(error))


if __name__ == "__main__":
    render_upload_page()
