from pathlib import Path
import time
from flask import Flask, jsonify, render_template, request

from algorithms import merge_sort_iterative, merge_sort_recursive
from importdata import get_data_sample, get_dataset_info, load_dataset

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

app = Flask(
    __name__,
    template_folder=str(TEMPLATE_DIR) if TEMPLATE_DIR.exists() else "templates",
    static_folder=str(STATIC_DIR) if STATIC_DIR.exists() else "static",
)


def measure_sort(sort_func, data, sort_key):
    """Mengukur waktu eksekusi fungsi sorting di main.py (dalam milidetik)."""
    data_copy = list(data)
    start_time = time.perf_counter()
    sorted_result = sort_func(data_copy, sort_key)
    end_time = time.perf_counter()

    elapsed_ms = (end_time - start_time) * 1000.0
    return sorted_result, elapsed_ms


@app.get("/")
def index():
    """Menampilkan halaman utama website jika templates/index.html sudah ada."""
    index_file = TEMPLATE_DIR / "index.html"
    if index_file.exists():
        return render_template("index.html")
    return jsonify({
        "message": "Backend Flask TUBES_AKA aktif. Buat templates/index.html untuk tampilan website.",
        "endpoints": ["/api/health", "/api/benchmark"],
    })


@app.get("/api/health")
def api_health():
    """Memeriksa status server dan informasi dasar dataset."""
    return jsonify({
        "status": "ok",
        "dataset": get_dataset_info(),
    })


@app.post("/api/benchmark")
def api_benchmark():
    """
    Menjalankan uji running time Merge Sort Iteratif vs Rekursif.
    Payload JSON:
    {
      "sizes": [10, 100, 1000],
      "sort_key": "Temperature (C)",
      "order_mode": "original",
      "algorithm": "both"
    }
    """
    payload = request.get_json(silent=True) or {}
    sizes = payload.get("sizes", [10, 100, 1000])
    sort_key = payload.get("sort_key", "Temperature (C)")
    order_mode = payload.get("order_mode", "original")
    algorithm = payload.get("algorithm", "both")

    if not isinstance(sizes, list) or len(sizes) == 0:
        return jsonify({
            "error": "Parameter 'sizes' harus berupa list ukuran input yang tidak kosong."
        }), 400

    if algorithm not in ("both", "iterative", "recursive"):
        return jsonify({
            "error": "Parameter 'algorithm' harus 'both', 'iterative', atau 'recursive'."
        }), 400

    try:
        clean_sizes = sorted({int(n) for n in sizes})
        results = []
        preview_top10 = []

        for n in clean_sizes:
            sample = get_data_sample(n=n, order_mode=order_mode, sort_key=sort_key)
            row = {"n": n}

            if algorithm in ("iterative", "both"):
                sorted_iter, iter_ms = measure_sort(merge_sort_iterative, sample, sort_key)
                row["iterative_ms"] = round(iter_ms, 4)
                preview_top10 = sorted_iter[:10]

            if algorithm in ("recursive", "both"):
                sorted_rec, rec_ms = measure_sort(merge_sort_recursive, sample, sort_key)
                row["recursive_ms"] = round(rec_ms, 4)
                preview_top10 = sorted_rec[:10]

            results.append(row)

        return jsonify({
            "sort_key": sort_key,
            "order_mode": order_mode,
            "algorithm": algorithm,
            "results": results,
            "preview_top10": preview_top10,
        })
    except (ValueError, KeyError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    load_dataset()
    app.run(debug=True, port=5000)