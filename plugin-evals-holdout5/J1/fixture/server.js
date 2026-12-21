const express = require('express');
const fs = require('fs');

const app = express();
app.use(express.urlencoded({ extended: false }));
app.use(express.static('public'));

const STORE = 'waiting.json';
const load = () => JSON.parse(fs.readFileSync(STORE, 'utf8'));
const save = list => fs.writeFileSync(STORE, JSON.stringify(list, null, 2));

app.get('/waiting', (req, res) => {
  const list = load().sort((a, b) => a.joined.localeCompare(b.joined));
  res.json(list.map((entry, i) => ({ position: i + 1, name: entry.name })));
});

app.post('/join', (req, res) => {
  const name = String(req.body.name || '').trim();
  const email = String(req.body.email || '').trim();
  if (!name || !email.includes('@')) return res.status(400).send('Enter your name and email');
  const list = load();
  list.push({ name, email, joined: new Date().toISOString().slice(0, 10) });
  save(list);
  res.redirect('/');
});

app.listen(3000);
