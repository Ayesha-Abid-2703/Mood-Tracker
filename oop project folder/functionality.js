const bubble = document.getElementById('bubble');
const bunny = document.getElementById('bunny');
const buttons = document.querySelectorAll('.moods button');

function bounce() {
  bunny.classList.remove('bounce');
  void bunny.offsetWidth; // restart the animation
  bunny.classList.add('bounce');
}

buttons.forEach((button) => {
  button.addEventListener('click', () => {
    buttons.forEach((b) => b.setAttribute('aria-pressed', b === button));
    bubble.textContent = button.dataset.text;
    bounce();
  });
});

bunny.addEventListener('click', bounce);

document.getElementById('start').addEventListener('click', () => {
  window.location.href = 'page2.html';
});

// Sparkle positions taken from the design: x, y, size
const sparkles = [
  [628, 181, 32], [92, 248, 22], [670, 248, 10], [115, 310, 11], [590, 506, 52],
  [188, 492, 10], [131, 570, 30], [630, 573, 28], [127, 782, 28], [648, 750, 10],
  [167, 850, 52], [597, 825, 34], [210, 880, 10],
];

sparkles.forEach(([x, y, size], index) => {
  const star = document.createElement('i');
  star.textContent = '✦';
  star.style.cssText = `left:${(x - size / 2) / 7.56}%; top:${(y - size / 2) / 13.44}%; font-size:${size / 7.56}cqw; animation-delay:${index * 0.2}s`;
  document.getElementById('sparkles').append(star);
});