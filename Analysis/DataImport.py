import pandas as pd
from pathlib import Path

def import_data(file):
    if hasattr(file, "name"):
        extension = Path(file.name).suffix.lower()
    else:
        extension = Path(file).suffix.lower()

    if hasattr(file, "seek"):
        file.seek(0)

    if extension == ".csv":
        try:
            df = pd.read_csv(file, encoding="utf-8")
        except UnicodeDecodeError:
            if hasattr(file, "seek"):
                file.seek(0)
            df = pd.read_csv(file, encoding="latin1")

    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file)

    else:
        raise ValueError("Unsupported file format")

    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"[\s-]+", "_", regex=True)
    )

    if df.columns.duplicated().any():
        raise ValueError("Duplicate column names detected")

    return df

if __name__ == "__main__":
    df = import_data("Dataset/global_sales_data.csv")

    print("DATA IMPORT SUCCESSFUL")
    print("Total Records:", len(df))
    print("Total Columns:", len(df.columns))
    print(df.head())