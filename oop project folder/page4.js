const API = 'http://127.0.0.1:8000';
const get = (id) => document.getElementById(id);
const EMOJI = { Happy: '😊', Excited: '🤩', Cozy: '🥰', Sleepy: '😴', Tired: '🥱', Sad: '🥺', Calm: '😌', Stressed: '😰', Angry: '😤', Mixed: '🫠' };

const load = (key) => JSON.parse(localStorage.getItem(key)) || [];
const save = (key, value) => localStorage.setItem(key, JSON.stringify(value));
// Date as YYYY-MM-DD (local time)
const dayKey = (d) => d.toLocaleDateString('en-CA');
const daysAgo = (n) => { const d = new Date(); d.setDate(d.getDate() - n); return d; };

let history = []; // comes from the backend
let notes = load('notes');
let view = 'week';
let offset = 0;

function showCalendar() {
  const today = new Date();
  let start;
  let length = 7;

  if (view === 'week') {
    start = daysAgo((today.getDay() + 6) % 7 - offset * 7); // Monday
    get('period').textContent = `Week of ${start.toLocaleDateString('en', { day: 'numeric', month: 'short' })}`;
  } else {
    start = new Date(today.getFullYear(), today.getMonth() + offset, 1);
    length = new Date(start.getFullYear(), start.getMonth() + 1, 0).getDate();
    get('period').textContent = start.toLocaleDateString('en', { month: 'long', year: 'numeric' });
  }

  const grid = get('calendar');
  grid.innerHTML = view === 'month' ? '<span></span>'.repeat((start.getDay() + 6) % 7) : '';

  for (let i = 0; i < length; i++) {
    const date = new Date(start.getFullYear(), start.getMonth(), start.getDate() + i);
    const entry = history.findLast((item) => item.date === dayKey(date));
    const cell = document.createElement('div');
    cell.className = dayKey(date) === dayKey(today) ? 'day today' : 'day';
    cell.innerHTML = `${date.getDate()}<b>${entry ? EMOJI[entry.mood] : '·'}</b>`;
    grid.append(cell);
  }
}

// Weekly report: last 7 days compared with the 7 days before
function showReport() {
  const week = history.filter((item) => item.date >= dayKey(daysAgo(6)));
  const before = history.filter((item) => item.date >= dayKey(daysAgo(13)) && item.date < dayKey(daysAgo(6)));
  const counts = {};
  week.forEach((item) => { counts[item.mood] = (counts[item.mood] || 0) + 1; });
  const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]);

  get('summary').textContent = sorted.length
    ? `This week: ${week.length} check-ins, last week: ${before.length}. Most recorded: ${sorted[0][0]} ${EMOJI[sorted[0][0]]}`
    : 'No check-ins this week yet.';
  get('report').innerHTML = sorted.map(([mood, total]) => `
    <div class="bar"><span>${EMOJI[mood]} ${mood}</span>
    <span class="track"><i class="fill" style="width:${total / week.length * 100}%"></i></span><span>${total}</span></div>`).join('');
}

// Show a list, newest first, with a delete button on each item
function showList(id, items, text, remove) {
  const list = get(id);
  list.innerHTML = items.length ? '' : '<li>Nothing here yet 🌷</li>';
  [...items].reverse().forEach((item) => {
    const row = document.createElement('li');
    const button = document.createElement('button');
    button.textContent = '🗑️';
    button.setAttribute('aria-label', 'Delete');
    button.addEventListener('click', () => remove(items.indexOf(item)));
    row.append(text(item), button);
    list.append(row);
  });
}

function showAll() {
  showCalendar();
  showReport();
  showList('history', history, (item) => `${EMOJI[item.mood] || '🙂'} ${item.mood}  •  ${item.date}`, deleteMood);
  showList('notes', notes, (item) => `${item.date}\n${item.text}`, deleteNote);
}

function deleteNote(index) {
  notes.splice(index, 1);
  save('notes', notes);
  showAll();
}

// Get (or delete) mood history using the Python API
async function requestHistory(path, method = 'GET') {
  try {
    const response = await fetch(API + path, { method });
    if (!response.ok) throw new Error('Request failed');
    history = await response.json();
    showAll();
  } catch (error) {
    console.error(error);
    get('summary').textContent = 'Server is off. Start it to see your saved moods.';
  }
}

const deleteMood = (index) => requestHistory(`/history/${index}`, 'DELETE');

function setView(name) {
  view = name;
  offset = 0;
  get('weekTab').setAttribute('aria-pressed', name === 'week');
  get('monthTab').setAttribute('aria-pressed', name === 'month');
  showCalendar();
}

get('weekTab').addEventListener('click', () => setView('week'));
get('monthTab').addEventListener('click', () => setView('month'));
get('prev').addEventListener('click', () => { offset--; showCalendar(); });
get('next').addEventListener('click', () => { offset++; showCalendar(); });

get('save').addEventListener('click', () => {
  const text = get('note').value.trim();
  if (!text) {
    get('status').textContent = 'Write something first 💭';
    return;
  }
  notes.push({ date: dayKey(new Date()), text });
  save('notes', notes);
  get('note').value = '';
  get('status').textContent = 'Note saved 💗';
  showAll();
});

showAll();
requestHistory('/history');
