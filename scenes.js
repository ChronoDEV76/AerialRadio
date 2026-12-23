const menu = document.querySelector('#menu');
function closeMenu() { menu.setAttribute('aria-expanded', 'false'); }
menu.onclick = () => menu.setAttribute('aria-expanded', String(menu.getAttribute('aria-expanded') !== 'true'));
document.querySelector('nav').onclick = closeMenu;
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    closeMenu();
    menu.focus();
  }
});
const photos = [
  ['highlands', 'A glacial river winding through Icelandic mountains at sunset'],
  ['islands', 'Forested islands in a bright turquoise lagoon in Palau'],
  ['ice', 'Greenland icebergs glowing in the last light of day']
];
const thumbs = [...document.querySelectorAll('.thumbs button')];
const image = document.querySelector('#land');
let index = 0;
function select(next) {
  index = (next + photos.length) % photos.length;
  const [file, alt] = photos[index];
  image.srcset = file + '840.webp 840w, ' + file + '1672.webp 1672w';
  image.src = file + '1672.webp';
  image.alt = 'Illustration of ' + alt;
  document.querySelector('#count').textContent = 'Scene 0' + (index + 1) + ' / 03';
  document.querySelector('#place').textContent = thumbs[index].getAttribute('aria-label');
  thumbs.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)));
}
thumbs.forEach((button, i) => { button.onclick = () => select(i); });
document.querySelectorAll('.arrows button').forEach((button, i) => {
  button.onclick = () => select(index + (i ? 1 : -1));
});
