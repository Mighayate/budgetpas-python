// Pembungkus Chart.js. Data dikirim dari backend lewat template (tojson).
function drawDoughnut(id, labels, values, colors) {
  new Chart(document.getElementById(id), {
    type: "doughnut",
    data: { labels: labels, datasets: [{ data: values, backgroundColor: colors }] },
    options: { maintainAspectRatio: false, plugins: { legend: { position: "right" } } }
  });
}

function drawBar(id, labels, values, colors) {
  new Chart(document.getElementById(id), {
    type: "bar",
    data: { labels: labels, datasets: [{ data: values, backgroundColor: colors, borderRadius: 6 }] },
    options: { maintainAspectRatio: false, plugins: { legend: { display: false } } }
  });
}

function drawLine(id, labels, values) {
  new Chart(document.getElementById(id), {
    type: "line",
    data: { labels: labels, datasets: [{ data: values, borderColor: "#128568", tension: 0.3, fill: false }] },
    options: { maintainAspectRatio: false, plugins: { legend: { display: false } } }
  });
}
