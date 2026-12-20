const sightings = JSON.parse(localStorage.getItem('birds') || '[]');
function show(bird) {
  const item = document.createElement('li');
  item.textContent = bird;
  document.querySelector('ol').append(item);
}
sightings.forEach(show);
document.querySelector('form').onsubmit = event => {
  event.preventDefault();
  const bird = document.querySelector('#species').value;
  sightings.push(bird);
  localStorage.setItem('birds', JSON.stringify(sightings));
  show(bird);
  event.target.reset();
  const audio = new AudioContext();
  const tone = audio.createOscillator();
  tone.connect(audio.destination);
  tone.onended = () => audio.close();
  tone.start();
  tone.stop(audio.currentTime + 0.08);
};
