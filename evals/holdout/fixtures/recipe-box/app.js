// Display behaviour, fixed for now.
const UNITS = 'metric';          // 'metric' or 'imperial'
const DEFAULT_SERVINGS = 4;
const SORT_ORDER = 'newest';     // 'newest' or 'alphabetical'

const recipes = JSON.parse(localStorage.getItem('recipes') || '[]');

function save() {
  localStorage.setItem('recipes', JSON.stringify(recipes));
}

function togglePin(id) {
  const recipe = recipes.find(r => r.id === id);
  recipe.pinned = !recipe.pinned;
  save();
  render();
}

function scale(recipe, servings) {
  return recipe.ingredients.map(item => ({
    ...item,
    quantity: Math.floor(item.quantity * servings / recipe.serves),
  }));
}

function convert(item) {
  if (UNITS === 'imperial' && item.unit === 'g') {
    return {...item, quantity: +(item.quantity / 28.35).toFixed(1), unit: 'oz'};
  }
  return item;
}

function sorted(list) {
  const byOrder = SORT_ORDER === 'alphabetical'
    ? (a, b) => a.title.localeCompare(b.title)
    : (a, b) => b.created - a.created;
  // Pinned recipes always come first.
  return [...list].sort((a, b) => (b.pinned ? 1 : 0) - (a.pinned ? 1 : 0) || byOrder(a, b));
}

function render() {
  const query = document.getElementById('search').value.toLowerCase();
  const list = document.getElementById('recipes');
  list.innerHTML = '';
  for (const recipe of sorted(recipes.filter(r => r.title.toLowerCase().includes(query)))) {
    const li = document.createElement('li');
    const lines = scale(recipe, DEFAULT_SERVINGS).map(convert)
      .map(i => `${i.quantity} ${i.unit} ${i.name}`).join(', ');
    li.textContent = `${recipe.pinned ? '📌 ' : ''}${recipe.title}: ${lines}`;
    li.onclick = () => togglePin(recipe.id);
    list.appendChild(li);
  }
}

document.getElementById('search').oninput = render;
render();
