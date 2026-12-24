// The parts every menu is made of, laid out like a printed menu card: name, dots, price, a line of text and small buttons.
// The look is in menu.css. Labels are written the short way, "Name · 12 coins": here the coins become a price with a coin.
// The words stay in the text (hidden, class vh), so a screen reader and the test modes still read the whole label.
import { icon } from './hud.js';

const make = (tag, className, ...inside) => { const e = document.createElement(tag); if (className) e.className = className; e.append(...inside); return e; };
const split = (text) => { const [, name, rest] = text.match(/^(.*?)\s+·\s+(.+)$/) ?? [null, text]; return { name, rest, coins: rest?.match(/^(\d+)( coins?)$/) }; };
function price(n, words = ' coins') {
  const e = make('span', 'price', String(n));
  e.insertAdjacentHTML('beforeend', icon('coin'));
  if (words) e.append(make('span', 'vh', words));
  return e;
}

// The head of a menu: its name in the middle, your coins on the left, or a second line ("level 2 of 5").
export function menuTitle(element, text) {
  const { name, rest, coins } = split(text);
  element.replaceChildren(make('span', '', name));
  if (rest) element.append(make('span', 'vh', text.slice(name.length, text.length - rest.length)), coins ? price(coins[1], coins[2]) : make('i', '', rest));
}

// One row: a picture, a name ("Name · 12 coins", "Name · yours"), a line of text and buttons.
export function sheetRow(image, title, text, ...buttons) {
  const { name, rest, coins } = split(title), buys = buttons.filter(b => b.dataset.price), li = make('li'), strong = make('strong', '', name), foot = make('div', 'foot', make('small', '', text));
  const cost = coins ? coins[1] : buys.length === 1 ? buys[0].dataset.price : null;
  if (image) { const img = make('img'); img.src = `./assets/shops/${image}.webp`; img.alt = ''; img.width = img.height = 52; li.append(img); }
  if (rest) strong.append(make('span', 'vh', ' · '), coins ? make('span', 'vh', rest) : make('i', '', rest));
  const head = make('div', 'head', strong);
  if (cost) {
    const tag = price(cost, '');
    tag.setAttribute('aria-hidden', 'true');                                // the name or the button says it already
    head.append(make('span', 'dots'), tag);
  }
  for (const b of buys) if (b.dataset.price === cost) b.classList.add('bare');       // the price stands beside the name, so the button needs only its word
  if (text.length > 90) foot.classList.add('long');                         // a long text gets the full width, the buttons stand below it
  if (buttons.length) foot.append(make('span', 'does', ...buttons));
  li.append(make('span', 'info', head, foot));
  return li;
}

export function sheetButton(label, onClick, off = false) {
  const e = make('button'), { name, coins } = split(label);
  if (coins) { e.append(name, make('span', 'cost', ' · ', price(coins[1], coins[2]))); e.classList.add('buy'); }
  else e.textContent = label;
  e.disabled = off;
  e.addEventListener('click', () => onClick(e));
  return e;
}

// Buys something, or says how many coins are missing. sheetRow shows the price beside the name.
export function buyButton(verb, cost, purse, onClick) {
  const short = cost - purse, e = sheetButton(short > 0 ? `Need ${short} more` : `${verb} · ${cost} coins`, onClick, short > 0);
  e.dataset.price = cost;
  return e;
}
