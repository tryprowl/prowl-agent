const month = document.querySelector('#month');
const form = document.querySelector('#expense');
const displayName = document.querySelector('#displayName');
const expenses = JSON.parse(localStorage.getItem('expenses') || '[]');
const today = new Date().toLocaleDateString('sv-SE');
month.value = today.slice(0, 7);
form.elements.date.value = today;
displayName.value = localStorage.getItem('displayName') || '';
displayName.onchange = () => localStorage.setItem('displayName', displayName.value);

function render() {
  const selected = expenses.filter(item => item.date.startsWith(month.value + '-'));
  const total = selected.reduce((sum, item) => sum + item.amount, 0);
  document.querySelector('#total').value = '₹' + total;
  document.querySelector('#reminder').textContent = dailyReminder(expenses, today);
}

form.onsubmit = event => {
  event.preventDefault();
  expenses.push({date: form.elements.date.value, amount: Number(form.elements.amount.value)});
  localStorage.setItem('expenses', JSON.stringify(expenses));
  form.elements.amount.value = '';
  render();
};
month.onchange = render;
render();
