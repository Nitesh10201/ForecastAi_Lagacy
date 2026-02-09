// Chart initialization and data handling
function formatToMonthYear(dateStr) {
  const date = new Date(dateStr);
  const month = date.toLocaleString('default', { month: 'short' });
  const year = date.getFullYear();
  return `${month}-${year}`;
}

function initializeChart(historicalData, forecastData) {
  const labels = historicalData.map(d => formatToMonthYear(d.Date))
    .concat(forecastData.map(d => formatToMonthYear(d.Date)));

  const historicalSales = historicalData.map(d => d.Sales);
  const forecastSales = forecastData.map(d => d.Forecast);
  const lowerCI = forecastData.map(d => d.Lower_CI);
  const upperCI = forecastData.map(d => d.Upper_CI);

  const fullForecast = new Array(historicalSales.length - 1).fill(null)
    .concat([historicalSales[historicalSales.length - 1]])
    .concat(forecastSales);

  const fullLower = new Array(historicalSales.length).fill(null).concat(lowerCI);
  const fullUpper = new Array(historicalSales.length).fill(null).concat(upperCI);

  const ctx = document.getElementById('forecastChart').getContext('2d');
  let chartInstance;

  function renderChart(type = 'line') {
    if (chartInstance) chartInstance.destroy();

    const isArea = type === 'area';
    const baseType = isArea ? 'line' : type;

    chartInstance = new Chart(ctx, {
      type: baseType,
      data: {
        labels,
        datasets: [
          {
            label: 'Historical Sales',
            data: historicalSales.concat(new Array(forecastSales.length).fill(null)),
            borderColor: '#2563eb',
            backgroundColor: isArea ? 'rgba(37, 99, 235, 0.3)' : '#2563eb',
            fill: isArea,
            pointRadius: 1,
            borderWidth: 2,
            tension: 0.3,
          },
          {
            label: 'Forecast',
            data: fullForecast,
            borderColor: '#10b981',
            backgroundColor: isArea ? 'rgba(16, 185, 129, 0.3)' : '#10b981',
            borderDash: [5, 5],
            fill: isArea,
            pointRadius: 2,
            tension: 0.3,
          },
          {
            label: 'Upper Bound',
            data: fullUpper,
            borderColor: '#eab308',
            borderDash: [3, 3],
            borderWidth: 1,
            pointRadius: 0,
            fill: false
          },
          {
            label: 'Lower Bound',
            data: fullLower,
            borderColor: '#ef4444',
            backgroundColor: 'rgba(239, 68, 68, 0.1)',
            borderWidth: 1,
            pointRadius: 0,
            fill: {
              target: '+1',
              above: 'rgba(16, 185, 129, 0.1)'
            }
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          title: {
            display: true,
            text: 'Sales Forecast'
          },
          legend: {
            position: 'top'
          },
          tooltip: {
            mode: 'index',
            intersect: false
          }
        },
        interaction: {
          mode: 'nearest',
          axis: 'x',
          intersect: false
        },
        scales: {
          x: {
            title: {
              display: true,
              text: 'Month'
            },
            ticks: {
              maxRotation: 45,
              minRotation: 45
            }
          },
          y: {
            beginAtZero: true,
            title: {
              display: true,
              text: 'Sales'
            }
          }
        }
      }
    });
  }

  // Initial render
  renderChart();

  // Chart type selection
  document.getElementById('chartType').addEventListener('change', function () {
    renderChart(this.value);
  });

  // Export CSV functionality
  document.getElementById('export-csv').addEventListener('click', function(e) {
    e.preventDefault();
    let csv = "Date,Forecast,Lower CI,Upper CI\n";
    forecastData.forEach(row => {
      const formattedDate = formatToMonthYear(row.Date);
      csv += `${formattedDate},${row.Forecast},${row.Lower_CI},${row.Upper_CI}\n`;
    });
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = "forecast.csv";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  });
}

// Export the initialization function
window.initializeChart = initializeChart; 