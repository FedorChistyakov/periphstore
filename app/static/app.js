let token = localStorage.getItem('tok') || '';
let cart = JSON.parse(localStorage.getItem('cart') || '[]');
let cat = '';
const H = h => ({ 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) });
const upd = () => {
  document.getElementById('cartCount').textContent = cart.reduce((s, i) => s + i.qty, 0);
  localStorage.setItem('cart', JSON.stringify(cart));
};
async function loadCats() {
  const r = await fetch('/api/catalog/categories').then(x => x.json());
  const nav = document.getElementById('cats');
  nav.innerHTML = '';
  const all = document.createElement('button');
  all.textContent = 'все';
  if (!cat) all.classList.add('on');
  all.onclick = () => { cat = ''; loadGoods(); loadCats(); };
  nav.appendChild(all);
  r.forEach(c => {
    const b = document.createElement('button');
    b.textContent = c.name;
    if (String(c.id) === String(cat)) b.classList.add('on');
    b.onclick = () => { cat = c.id; loadGoods(); loadCats(); };
    nav.appendChild(b);
  });
}
async function loadGoods() {
  const q = document.getElementById('search').value;
  let url = '/api/catalog/products?';
  if (cat) url += 'category_id=' + cat + '&';
  if (q) url += 'q=' + encodeURIComponent(q);
  const goods = await fetch(url).then(x => x.json());
  const g = document.getElementById('grid');
  g.innerHTML = '';
  goods.forEach(p => {
    const d = document.createElement('div');
    d.className = 'card';
    d.innerHTML = `<div class="em">${p.image_emoji}</div><h4>${p.title}</h4>
      <div class="br">${p.brand} · ${p.category_name}</div>
      <div class="pr">${p.price} ₽</div><div class="st">в наличии: ${p.stock}</div>
      <div class="row"><button>в корзину</button></div>`;
    d.querySelector('button').onclick = () => {
      const f = cart.find(i => i.id === p.id);
      if (f) f.qty++;
      else cart.push({ id: p.id, title: p.title, price: p.price, qty: 1 });
      upd(); renderCart();
    };
    g.appendChild(d);
  });
}
function renderCart() {
  const l = document.getElementById('cartList');
  const total = cart.reduce((s, i) => s + i.price * i.qty, 0);
  l.innerHTML = cart.map(i => `<div>${i.title} × ${i.qty} — ${i.price * i.qty} ₽</div>`).join('') || 'пусто';
  document.getElementById('cartTotal').textContent = 'итого: ' + total + ' ₽';
}
document.getElementById('search').oninput = loadGoods;
document.getElementById('cartBtn').onclick = () => { renderCart(); cartDlg.showModal(); };
document.getElementById('authBtn').onclick = () => authDlg.showModal();
document.getElementById('ordersBtn').onclick = async () => {
  if (!token) { authDlg.showModal(); return; }
  const o = await fetch('/api/orders', { headers: H() }).then(x => x.json());
  document.getElementById('ordersList').innerHTML =
    o.map(x => `<div class="ord">заказ #${x.id} · ${x.status} · ${x.total} ₽<br>${x.items.map(i => i.title + ' ×' + i.qty).join(', ')}</div>`).join('') || 'заказов пока нет';
  ordersDlg.showModal();
};
document.getElementById('doLogin').onclick = async () => {
  const fd = new FormData();
  fd.append('username', email.value); fd.append('password', pass.value);
  const r = await fetch('/api/auth/login', { method: 'POST', body: fd }).then(x => x.json());
  if (r.access_token) { token = r.access_token; localStorage.setItem('tok', token); authMsg.textContent = 'готово, вы вошли'; authDlg.close(); }
  else authMsg.textContent = 'не вышло: ' + JSON.stringify(r);
};
document.getElementById('doReg').onclick = async () => {
  const r = await fetch('/api/auth/register', { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: email.value, name: name.value, password: pass.value }) }).then(x => x.json());
  authMsg.textContent = r.id ? 'аккаунт создан, теперь войдите' : JSON.stringify(r);
};
document.getElementById('doOrder').onclick = async () => {
  const r = await fetch('/api/orders', { method: 'POST', headers: H(),
    body: JSON.stringify({ items: cart.map(i => ({ product_id: i.id, qty: i.qty })) }) }).then(x => x.json());
  if (r.id) { cartMsg.textContent = 'заказ #' + r.id + ' оформлен, подтверждение уже летит'; cart = []; upd(); renderCart(); }
  else cartMsg.textContent = 'ошибка: ' + JSON.stringify(r);
};
loadCats(); loadGoods(); upd();
