function dailyReminder(expenses, today) {
  return expenses.some(item => item.date === today) ? '' : 'Log your spending for today.';
}
