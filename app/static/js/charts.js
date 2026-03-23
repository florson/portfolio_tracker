const axisColor = "rgba(110, 231, 183, 0.35)";
const tickColor = "rgba(167, 243, 208, 0.85)";

const historyCanvas = document.getElementById("value-history-chart");
if (historyCanvas) {
  new Chart(historyCanvas, {
    type: "line",
    data: {
      labels: ["T-4", "T-3", "T-2", "T-1", "Now"],
      datasets: [{
        label: "Portfolio value",
        data: [0, 0, 0, 0, 0],
        borderColor: "#22c55e",
        backgroundColor: "rgba(34, 197, 94, 0.12)",
        tension: 0.25,
        fill: true
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false }
      },
      scales: {
        x: { ticks: { color: tickColor }, grid: { color: axisColor } },
        y: { ticks: { color: tickColor }, grid: { color: axisColor } }
      }
    }
  });
}

const allocationCanvas = document.getElementById("allocation-chart");
if (allocationCanvas) {
  new Chart(allocationCanvas, {
    type: "doughnut",
    data: {
      labels: ["Cash", "Positions"],
      datasets: [{
        data: [100, 0],
        backgroundColor: ["#0f766e", "#22c55e"],
        borderColor: "#020617"
      }]
    },
    options: {
      plugins: {
        legend: {
          labels: { color: tickColor }
        }
      }
    }
  });
}

