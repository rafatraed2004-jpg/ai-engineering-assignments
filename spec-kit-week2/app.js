const quotes = [
  {text: 'Well begun is half done.', author: 'Aristotle'},
  {text: 'The unexamined life is not worth living.', author: 'Socrates'},
  {text: 'Knowledge is power.', author: 'Francis Bacon'},
  {text: 'Nothing will work unless you do.', author: 'Maya Angelou'}
];
let favorites = [];
try {
  const saved = JSON.parse(localStorage.getItem('favoriteQuotes') || '[]');
  if (Array.isArray(saved)) {
    favorites = [...new Set(saved.filter(i => Number.isInteger(i) && quotes[i]))];
  }
} catch {
  // Start with no favorites when saved data is unavailable or invalid.
}
let current = Math.floor(Math.random() * quotes.length);
const button = document.querySelector('#favorite');
function render() {
  document.querySelector('#quote').textContent = quotes[current].text;
  document.querySelector('#author').textContent = quotes[current].author;
  const selected = favorites.includes(current);
  button.textContent = selected ? 'Remove favorite' : 'Favorite';
  button.setAttribute('aria-pressed', selected);
  const list = document.querySelector('#favorites');
  list.replaceChildren(...favorites.map(i => {
    const li = document.createElement('li');
    li.textContent = quotes[i].text;
    return li;
  }));
}
document.querySelector('#next').onclick = () => {
  const offset = 1 + Math.floor(Math.random() * (quotes.length - 1));
  current = (current + offset) % quotes.length;
  render();
};
button.onclick = () => {
  favorites = favorites.includes(current) ? favorites.filter(i => i !== current) : [...favorites, current];
  try {
    localStorage.setItem('favoriteQuotes', JSON.stringify(favorites));
  } catch {
    // Keep the current page's favorites when the browser denies storage.
  }
  render();
};
render();
