const books = JSON.parse(localStorage.getItem('books') || '[]');

function save() {
  localStorage.setItem('books', JSON.stringify(books));
}

function vote(index) {
  books[index].votes = (books[index].votes || 0) + 1;
  render();
}

function render() {
  const list = document.getElementById('books');
  list.innerHTML = '';
  books.forEach((book, i) => {
    const li = document.createElement('li');
    li.textContent = `${book.title} (${book.votes || 0} votes) `;
    const button = document.createElement('button');
    button.textContent = 'Vote';
    button.onclick = () => vote(i);
    li.appendChild(button);
    list.appendChild(li);
  });
}

document.getElementById('suggest').onsubmit = event => {
  event.preventDefault();
  const title = document.getElementById('title').value.trim();
  if (!title) {
    document.getElementById('error').textContent = 'Enter a title first.';
    return;
  }
  document.getElementById('error').textContent = '';
  books.push({title, votes: 0});
  save();
  render();
};

render();
