
import pandas as pd


def load_dataset(uploaded_file):
    """
    Load CSV or Excel files into a Pandas DataFrame.
    """

    if uploaded_file is None:
        raise ValueError("Please upload a dataset.")

    file_name = uploaded_file.name.lower()

    try:
        if file_name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)

        elif file_name.endswith(".xlsx"):
            df = pd.read_excel(uploaded_file, engine="openpyxl")

        elif file_name.endswith(".xls"):
            df = pd.read_excel(uploaded_file, engine="xlrd")

        else:
            raise ValueError(
                "Unsupported file format. Please upload CSV or Excel."
            )

        if df.empty:
            raise ValueError("The uploaded dataset is empty.")

        return df

    except Exception as error:
        raise ValueError(f"Dataset loading failed: {error}")


def get_dataset_info(df):
    """
    Return basic information about the uploaded dataset.
    """

    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "column_names": df.columns.tolist(),
        "data_types": df.dtypes.astype(str).to_dict(),
        "missing_values": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum())
    }
