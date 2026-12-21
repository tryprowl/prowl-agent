const DAY = 24 * 60 * 60 * 1000;
const decks = JSON.parse(localStorage.getItem('decks') || '[]');
const prefs = JSON.parse(localStorage.getItem('prefs') || '{"shuffle": false}');
let queue = [];

function saveDecks() {
  localStorage.setItem('decks', JSON.stringify(decks));
}

function dueCards(deck) {
  return deck.cards.filter(card => (card.due || 0) <= Date.now());
}

function renderDecks() {
  const list = document.getElementById('decks');
  list.innerHTML = '';
  decks.forEach(deck => {
    const li = document.createElement('li');
    li.textContent = `${deck.name}: ${deck.cards.length} cards, ${dueCards(deck).length} due `;
    const start = document.createElement('button');
    start.textContent = 'Start review';
    start.onclick = () => startReview(deck);
    li.appendChild(start);
    list.appendChild(li);
  });
}

function startReview(deck) {
  queue = dueCards(deck);
  if (prefs.shuffle) queue.sort(() => Math.random() - 0.5);
  document.getElementById('review').hidden = false;
  showCard();
}

function showCard() {
  const card = queue[0];
  if (!card) {
    document.getElementById('review').hidden = true;
    renderDecks();
    return;
  }
  document.getElementById('front').textContent = card.front;
  document.getElementById('back').textContent = card.back;
  document.getElementById('back').hidden = true;
}

function rate(good) {
  const card = queue.shift();
  card.interval = good ? (card.interval || 1) * 2 : 1;
  card.due = Date.now() + card.interval * DAY;
  showCard();
}

document.getElementById('flip').onclick = () => { document.getElementById('back').hidden = false; };
document.getElementById('again').onclick = () => rate(false);
document.getElementById('good').onclick = () => rate(true);
document.getElementById('shuffle').checked = prefs.shuffle;
document.getElementById('shuffle').onchange = event => {
  prefs.shuffle = event.target.checked;
  localStorage.setItem('prefs', JSON.stringify(prefs));
};

renderDecks();
