const guides = [
  {title: 'Install Relay', href: 'install.html'},
  {title: 'Upgrade Relay', href: 'upgrade.html'}
];
const query = document.querySelector('#query');
const results = document.querySelector('#results');
query.oninput = () => {
  const term = query.value.trim().toLowerCase();
  results.replaceChildren();
  for (const guide of guides) {
    if (!guide.title.toLowerCase().includes(term)) continue;
    const item = document.createElement('li');
    item.textContent = guide.title;
    results.append(item);
  }
};
