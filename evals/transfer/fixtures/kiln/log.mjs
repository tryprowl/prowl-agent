import { readFileSync } from 'node:fs';
const batches = JSON.parse(readFileSync(new URL('./firings.json', import.meta.url)));
for (const row of batches) {
  console.log(row.batch, Math.round(100 * row.survived / row.loaded) + '% intact');
}
