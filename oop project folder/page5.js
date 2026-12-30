const API = 'http://127.0.0.1:8000';
const COLORS = ['#F4A7C3', '#A7D8F0', '#C8B6E8', '#FFD6A5', '#B8E0D2', '#F6C6D6', '#FFC2B4'];
const get = (id) => document.getElementById(id);

// One bar of a chart (height is a percentage of the biggest value)
const bar = (value, max, color) =>
  `<div class="bar" style="height:${value / max * 85}%; background:${color}"><span>${value || ''}</span></div>`;

const column = (label, bars) =>
  `<div class="column"><div class="bars">${bars}</div>${label}</div>`;

function showComparison(rows) {
  const max = Math.max(1, ...rows.flatMap((row) => [row.current, row.previous]));
  get('comparison').innerHTML = rows
    .map((row) => column(row.mood, bar(row.current, max, '#F4A7C3') + bar(row.previous, max, '#A7D8F0')))
    .join('');
}

function showDistribution(distribution) {
  const entries = Object.entries(distribution);
  const total = entries.reduce((sum, [, count]) => sum + count, 0);
  let end = 0;
  const slices = [];

  get('keys').innerHTML = entries.map(([mood, count], i) => {
    const percent = count / total * 100;
    const color = COLORS[i % COLORS.length];
    slices.push(`${color} ${end}% ${end + percent}%`);
    end += percent;
    return `<li><i style="background:${color}"></i>${mood} ${percent.toFixed(1)}%</li>`;
  }).join('');

  if (total) get('donut').style.background = `conic-gradient(${slices.join(', ')})`;
}

function showIntensity(intensity) {
  const entries = Object.entries(intensity);
  get('intensity').innerHTML = entries.length
    ? entries.map(([mood, value], i) => column(mood, bar(value, 5, COLORS[i % COLORS.length]))).join('')
    : 'No weekly records yet.';
}

// Get the report from the Python API
async function loadReport() {
  try {
    const response = await fetch(`${API}/report`);
    if (!response.ok) throw new Error('Request failed');
    const data = await response.json();

    get('total').textContent = data.total;
    get('week').textContent = data.this_week;
    get('top').textContent = data.most_common || '–';
    showComparison(data.comparison);
    showDistribution(data.distribution);
    showIntensity(data.intensity);

    if (data.most_common) {
      const trigger = data.common_trigger ? ` Most selected trigger: ${data.common_trigger}.` : '';
      get('insight').textContent =
        `Most recorded mood: ${data.most_common}. Last week you had ${data.last_week} check-ins.${trigger}`;
    }
    get('status').textContent = data.total ? '' : 'No check-ins yet. Add one from Page 2 🌸';
  } catch (error) {
    console.error(error);
    get('status').textContent = 'Could not load the report. Please start the server.';
  }
}

loadReport();
