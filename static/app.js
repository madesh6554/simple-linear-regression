const billRange = document.getElementById('billRange');
const billDisplay = document.getElementById('billDisplay');
const tipValue = document.getElementById('tipValue');
const tipPercent = document.getElementById('tipPercent');
const feedback = document.getElementById('feedback');
const equation = document.getElementById('equation');
const quickPickButtons = document.querySelectorAll('.quick-picks button');

let chart;

function updateFeedback(percent) {
  if (percent === 0) {
    feedback.textContent = 'Move the slider above ₹0 to estimate the tip.';
    feedback.style.color = '#64748b';
  } else if (percent < 10) {
    feedback.textContent = 'Tip is on the lower side. You may want to round up.';
    feedback.style.color = '#b45309';
  } else if (percent <= 20) {
    feedback.textContent = 'Great! This is a balanced tip range.';
    feedback.style.color = '#15803d';
  } else {
    feedback.textContent = 'Generous tip 👏';
    feedback.style.color = '#0f766e';
  }
}

async function fetchPrediction(bill) {
  const response = await fetch('/predict', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ bill }),
  });

  if (!response.ok) {
    throw new Error('Failed to fetch prediction.');
  }

  return response.json();
}

async function refreshPrediction() {
  const bill = Number(billRange.value);
  billDisplay.textContent = `₹${bill}`;

  try {
    const data = await fetchPrediction(bill);
    tipValue.textContent = `₹${data.predicted_tip.toFixed(2)}`;
    tipPercent.textContent = `${data.tip_percent.toFixed(1)}% of bill`;
    updateFeedback(data.tip_percent);
  } catch (error) {
    tipValue.textContent = 'Error';
    tipPercent.textContent = '';
    feedback.textContent = error.message;
    feedback.style.color = '#dc2626';
  }
}

async function initChart() {
  const response = await fetch('/line-data');
  if (!response.ok) {
    equation.textContent = 'Unable to load chart data.';
    return;
  }

  const data = await response.json();
  const labels = data.points.map((p) => p.bill);
  const values = data.points.map((p) => p.tip);

  const ctx = document.getElementById('lineChart').getContext('2d');
  chart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Predicted Tip (₹)',
          data: values,
          fill: false,
          borderColor: '#2563eb',
          backgroundColor: '#2563eb',
          borderWidth: 3,
          tension: 0.25,
          pointRadius: 0,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { title: { display: true, text: 'Bill Amount (₹)' } },
        y: { title: { display: true, text: 'Predicted Tip (₹)' } },
      },
    },
  });

  equation.textContent = data.equation || '';
}

billRange.addEventListener('input', refreshPrediction);

quickPickButtons.forEach((button) => {
  button.addEventListener('click', () => {
    billRange.value = button.dataset.bill;
    refreshPrediction();
  });
});

refreshPrediction();
initChart();
