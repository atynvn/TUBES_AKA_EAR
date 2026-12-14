from pathlib import Path
from typing import Any
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET_PATH = BASE_DIR / "weatherHistory.csv"
DEFAULT_COLUMNS = [
    "Formatted Date",
    "Summary",
    "Precip Type",
    "Temperature (C)",
    "Humidity",
]

_CACHED_DF: pd.DataFrame | None = None


def load_dataset(
    csv_path: Path = DEFAULT_DATASET_PATH,
    force_reload: bool = False,
) -> pd.DataFrame:
    """Memuat dataset cuaca dari CSV dan menyimpannya di memori (cache)."""
    global _CACHED_DF

    if _CACHED_DF is not None and not force_reload:
        return _CACHED_DF

    if not csv_path.exists():
        raise FileNotFoundError(f"File dataset tidak ditemukan di: {csv_path}")

    df = pd.read_csv(csv_path)
    _CACHED_DF = df
    return _CACHED_DF


def get_data_sample(
    n: int,
    columns: list[str] | None = None,
    order_mode: str = "original",
    sort_key: str = "Temperature (C)",
) -> list[dict[str, Any]]:
    """
    Mengambil N data sesuai mode urutan:
    - 'original'  : urutan asli dari dataset
    - 'sorted_asc': terurut naik berdasarkan sort_key
    - 'sorted_desc': terurut turun berdasarkan sort_key
    """
    df = load_dataset()
    total_rows = len(df)

    if n < 1:
        raise ValueError("Ukuran input (N) minimal harus 1.")
    if n > total_rows:
        raise ValueError(f"Ukuran input (N={n}) melebihi jumlah data ({total_rows}).")

    selected_cols = columns if columns else DEFAULT_COLUMNS
    missing_cols = [col for col in selected_cols if col not in df.columns]
    if missing_cols:
        raise KeyError(f"Kolom tidak ditemukan di dataset: {missing_cols}")

    working_df = df[selected_cols].dropna(subset=[sort_key]).copy()

    if order_mode == "sorted_asc":
        working_df = working_df.sort_values(by=sort_key, ascending=True)
    elif order_mode == "sorted_desc":
        working_df = working_df.sort_values(by=sort_key, ascending=False)
    elif order_mode != "original":
        raise ValueError("order_mode harus 'original', 'sorted_asc', atau 'sorted_desc'.")

    return working_df.head(n).to_dict(orient="records")


def get_dataset_info() -> dict[str, Any]:
    """Mengembalikan ringkasan metadata dataset untuk kebutuhan tampilan website."""
    df = load_dataset()
    return {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "columns": df.columns.tolist(),
    }