const get = (id) => document.getElementById(id);

const about = {
  Excited: 'A bright and lively mood,<br>full of energy and sparkle.',
  Cozy: 'A calm and content mood,<br>filled with warmth and comfort.',
  Sleepy: 'A slow and quiet mood,<br>ready for a little rest.',
  Sad: 'A tender and heavy mood,<br>be gentle with yourself.',
  Calm: 'A peaceful and steady mood,<br>light and relaxed.',
  Happy: 'A bright and cheerful mood,<br>enjoy every moment of it.',
  Stressed: 'A busy and tense mood,<br>take one step at a time.',
  Angry: 'A heated and restless mood,<br>pause and give yourself space.',
  Tired: 'A low energy mood,<br>you deserve some rest.',
  Mixed: 'A few feelings at once,<br>and that is okay.',
};

// Result sent by the backend on screen 2
const result = JSON.parse(localStorage.getItem('result')) || {
  label: 'Cozy',
  songs: [],
  quote: 'You are enough.',
  breathing: 'Take a deep breath and relax.',
  trigger_suggestion: 'Enjoy a warm drink or your favorite hobby.',
};

get('mood').textContent = `${result.label}!`;
get('about').innerHTML = about[result.label];
get('letter').querySelector('small').textContent = `“${result.quote}” ♡`;
get('message').innerHTML = `It’s okay to feel ${result.label.toLowerCase()}. Take your time,<br>and be kind to yourself. ♡`;

function show(title, message) {
  get('title').textContent = title;
  get('message').textContent = message;
}

// Music: songs from SongSuggestion, one per click
let song = 0;
get('music').addEventListener('click', () => {
  if (!result.songs.length) {
    show('Music for you', 'Pick a mood first to get songs. ♫');
    return;
  }
  const [name, url] = result.songs[song++ % result.songs.length];
  const link = document.createElement('a');
  link.href = url;
  link.target = '_blank';
  link.textContent = `▶ ${name}`;
  show('Music for you', '');
  get('message').append(link);
});

// Breathing: exercise from BreathingSuggestion, the lotus grows and shrinks
get('lotus').addEventListener('click', () => {
  const on = get('lotus').classList.toggle('active');
  show('Breathing exercise', on ? result.breathing : 'Well done. ♡');
});

// Quote from QuoteSuggestion, tip from TriggerSuggestion
get('letter').addEventListener('click', () => show('Motivational quote', result.quote));
get('cup').addEventListener('click', () => show('Self-care tip', result.trigger_suggestion));

// Stars and clouds: x, y, size (design pixels)
function decorate(type, x, y, size) {
  const item = document.createElement('i');
  item.className = type;
  item.style.left = `${x / 10.24}%`;
  item.style.top = `${y / 15.36}%`;
  if (type === 'star') {
    item.textContent = '✦';
    item.style.fontSize = `${size / 10.24}cqw`;
  }
  document.querySelector('.app').prepend(item);
}

[[210, 65, 28], [762, 88, 42], [30, 225, 34], [905, 320, 36], [952, 542, 28], [100, 1340, 28], [890, 1340, 28]]
  .forEach(([x, y, size]) => decorate('star', x, y, size));
[[-90, 560], [920, 250], [-50, 1440], [890, 1440]].forEach(([x, y]) => decorate('cloud', x, y));