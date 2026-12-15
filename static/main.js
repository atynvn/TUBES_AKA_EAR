let chartInstance = null;

function renderChart(results, algorithm) {
  const labels = results.map((r) => r.n);
  const datasets = [];

  if (algorithm === "both" || algorithm === "iterative") {
    datasets.push({
      label: "Iteratif (ms)",
      data: results.map((r) => r.iterative_ms ?? null),
      borderColor: "#38bdf8",
      backgroundColor: "#38bdf8",
      tension: 0.2
    });
  }

  if (algorithm === "both" || algorithm === "recursive") {
    datasets.push({
      label: "Rekursif (ms)",
      data: results.map((r) => r.recursive_ms ?? null),
      borderColor: "#f97316",
      backgroundColor: "#f97316",
      tension: 0.2
    });
  }

  const ctx = document.getElementById("runtimeChart").getContext("2d");
  if (chartInstance) {
    chartInstance.destroy();
  }
  chartInstance = new Chart(ctx, {
    type: "line",
    data: { labels, datasets },
    options: {
      responsive: true,
      scales: {
        x: {
          title: { display: true, text: "Ukuran Input (N)", color: "#cbd5e1" },
          ticks: { color: "#cbd5e1" }
        },
        y: {
          title: { display: true, text: "Running Time (ms)", color: "#cbd5e1" },
          ticks: { color: "#cbd5e1" }
        }
      },
      plugins: {
        legend: { labels: { color: "#e2e8f0" } }
      }
    }
  });
}

function renderTable(results, algorithm) {
  const head = document.getElementById("tableHead");
  const body = document.getElementById("tableBody");

  let headHtml = "<th>Input Size (N)</th>";
  if (algorithm === "both" || algorithm === "iterative") headHtml += "<th>Iteratif (ms)</th>";
  if (algorithm === "both" || algorithm === "recursive") headHtml += "<th>Rekursif (ms)</th>";
  head.innerHTML = headHtml;

  body.innerHTML = results.map((r) => {
    let rowHtml = `<td>${r.n}</td>`;
    if (algorithm === "both" || algorithm === "iterative") {
      rowHtml += `<td>${r.iterative_ms !== undefined ? r.iterative_ms : "-"}</td>`;
    }
    if (algorithm === "both" || algorithm === "recursive") {
      rowHtml += `<td>${r.recursive_ms !== undefined ? r.recursive_ms : "-"}</td>`;
    }
    return `<tr>${rowHtml}</tr>`;
  }).join("");
}

function renderPreview(previewRows) {
  const body = document.getElementById("previewBody");
  if (!previewRows || previewRows.length === 0) {
    body.innerHTML = '<tr><td colspan="5">Tidak ada data pratinjau.</td></tr>';
    return;
  }
  body.innerHTML = previewRows.map((item) => `
    <tr>
      <td>${item["Formatted Date"] ?? "-"}</td>
      <td>${item["Summary"] ?? "-"}</td>
      <td>${item["Precip Type"] ?? "-"}</td>
      <td>${item["Temperature (C)"] ?? "-"}</td>
      <td>${item["Humidity"] ?? "-"}</td>
    </tr>
  `).join("");
}

document.getElementById("runBtn").addEventListener("click", async () => {
  const errorEl = document.getElementById("errorMsg");
  errorEl.textContent = "";

  const algorithm = document.getElementById("algorithm").value;
  const sortKey = document.getElementById("sortKey").value;
  const orderMode = document.getElementById("orderMode").value;
  const rawSizes = document.getElementById("sizesInput").value;

  const sizes = rawSizes
    .split(",")
    .map((s) => parseInt(s.trim(), 10))
    .filter((n) => !Number.isNaN(n) && n > 0);

  if (sizes.length === 0) {
    errorEl.textContent = "Masukkan minimal satu ukuran input (N) berupa angka positif.";
    return;
  }

  try {
    const res = await fetch("/api/benchmark", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        sizes,
        sort_key: sortKey,
        order_mode: orderMode,
        algorithm
      })
    });
    const data = await res.json();
    if (!res.ok) {
      errorEl.textContent = data.error || "Terjadi kesalahan saat menjalankan benchmark.";
      return;
    }
    renderTable(data.results, algorithm);
    renderChart(data.results, algorithm);
    renderPreview(data.preview_top10);
  } catch (err) {
    errorEl.textContent = "Gagal menghubungi server Flask: " + err.message;
  }
});