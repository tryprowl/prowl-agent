const express = require('express');
const fs = require('fs');

const app = express();
app.use(express.json());
app.use(express.static('public'));

const STORE = 'runs.json';
const load = () => JSON.parse(fs.readFileSync(STORE, 'utf8'));
const save = runs => fs.writeFileSync(STORE, JSON.stringify(runs, null, 2));

app.get('/runs', (req, res) => res.json(load()));

app.post('/runs/:id/signups', (req, res) => {
  const runs = load();
  const run = runs.find(r => r.id === Number(req.params.id));
  if (!run) return res.status(404).json({ error: 'No such run' });
  const name = String(req.body.name || '').trim();
  if (!name) return res.status(400).json({ error: 'Enter your name' });
  if (run.signups.length >= run.capacity) {
    return res.status(409).json({ error: 'This run is full' });
  }
  run.signups.push({ name, at: new Date().toISOString() });
  save(runs);
  res.status(201).json(run);
});

app.listen(3000);
