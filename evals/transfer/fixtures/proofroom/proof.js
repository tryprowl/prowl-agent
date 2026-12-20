const save = document.querySelector('#save');
const selected = () => Array.from(document.querySelectorAll('input:checked'), input => input.value);
document.addEventListener('change', () => {
  save.disabled = selected().length === 0;
});
save.addEventListener('click', () => {
  document.querySelector('output').textContent = selected().length + ' proofs ready';
});
