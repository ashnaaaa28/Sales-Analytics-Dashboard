"""Load and clean the Superstore data."""
from pathlib import Path
import pandas as pd

DATA = Path(__file__).parent / "data" / "sales.csv"

def load_data():
    df = pd.read_csv(DATA, encoding="latin-1")
    # The raw file ends with a list of returned orders (no Order Date): not sales rows
    df = df.dropna(subset=["Order Date"]).copy()
    for col in ["Order Date", "Ship Date"]:
        df[col] = pd.to_datetime(df[col], format="%m/%d/%Y")
    df["Quantity"] = df["Quantity"].astype(int)
    return df.reset_index(drop=True)
