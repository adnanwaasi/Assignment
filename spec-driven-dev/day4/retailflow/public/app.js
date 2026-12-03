// ---------- Cart helpers (used on both pages) ----------

function getCart() {
  return JSON.parse(localStorage.getItem('rf-cart') || '[]');
}

function saveCart(cart) {
  localStorage.setItem('rf-cart', JSON.stringify(cart));
}

function addToCart(product) {
  const cart = getCart();
  const existing = cart.find((item) => item.id === product.id);
  if (existing) {
    existing.quantity += 1;
  } else {
    cart.push({ id: product.id, name: product.name, price: product.price, emoji: product.emoji, quantity: 1 });
  }
  saveCart(cart);
}

function getCartTotal(cart) {
  return cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
}

function formatPrice(value) {
  return '£' + value.toFixed(2);
}

// ---------- index.html ----------

if (document.getElementById('product-grid')) {
  const grid = document.getElementById('product-grid');
  const cartPanel = document.getElementById('cart-panel');

  function updateCartDisplay() {
    const cart = getCart();
    const count = cart.reduce((sum, item) => sum + item.quantity, 0);
    document.getElementById('cart-count').textContent = count;

    const itemsEl = document.getElementById('cart-items');
    if (cart.length === 0) {
      itemsEl.innerHTML = '<p>Your cart is empty.</p>';
    } else {
      itemsEl.innerHTML = cart
        .map((item) => `<div class="cart-item"><span>${item.emoji} ${item.name} × ${item.quantity}</span><span>${formatPrice(item.price * item.quantity)}</span></div>`)
        .join('');
    }
    document.getElementById('cart-total').textContent = 'Total: ' + formatPrice(getCartTotal(cart));
  }

  fetch('/api/products')
    .then((res) => res.json())
    .then((products) => {
      products.forEach((product) => {
        const card = document.createElement('div');
        card.className = 'product-card';
        card.innerHTML = `
          <div class="product-emoji">${product.emoji}</div>
          <div class="product-name">${product.name}</div>
          <div class="product-price">${formatPrice(product.price)}</div>
          <div class="product-description">${product.description}</div>
          <button class="add-to-cart-btn">Add to Cart</button>
        `;
        card.querySelector('.add-to-cart-btn').addEventListener('click', () => {
          addToCart(product);
          updateCartDisplay();
        });
        grid.appendChild(card);
      });
    });

  document.getElementById('cart-btn').addEventListener('click', () => {
    cartPanel.classList.toggle('open');
  });

  document.getElementById('close-cart').addEventListener('click', () => {
    cartPanel.classList.remove('open');
  });

  document.getElementById('checkout-btn').addEventListener('click', () => {
    if (getCart().length === 0) {
      alert('Your cart is empty.');
    } else {
      window.location = 'checkout.html';
    }
  });

  document.getElementById('toggle-peak-btn').addEventListener('click', () => {
    fetch('/api/admin/toggle-peak', { method: 'POST' })
      .then((res) => res.json())
      .then((data) => {
        document.getElementById('peak-status').textContent = data.peakMode ? 'ON' : 'OFF';
        document.getElementById('toggle-peak-btn').textContent = data.peakMode ? 'Disable Peak Load' : 'Enable Peak Load';
        document.getElementById('sim-bar').classList.toggle('peak-active', data.peakMode);
      });
  });

  updateCartDisplay();
}

// ---------- checkout.html ----------

if (document.getElementById('payment-form')) {
  const cart = getCart();

  if (cart.length === 0) {
    window.location = 'index.html';
  }

  const summary = document.getElementById('order-summary');
  summary.innerHTML =
    '<h3>Order Summary</h3>' +
    cart.map((item) => `<div class="cart-item"><span>${item.emoji} ${item.name} × ${item.quantity}</span><span>${formatPrice(item.price * item.quantity)}</span></div>`).join('') +
    `<div class="cart-total">Total: ${formatPrice(getCartTotal(cart))}</div>`;

  const status = document.getElementById('payment-status');

  // Intentional issues (training exercise): no timeout, no AbortController,
  // Pay Now is not disabled, no elapsed time shown.
  function handlePayment(event) {
    event.preventDefault();

    status.className = 'payment-status';
    status.innerHTML = '<div class="spinner"></div><p>Processing payment...</p>';
    status.style.display = 'block';

    fetch('/api/checkout', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ cart: getCart() })
    })
      .then((res) => res.json())
      .then((data) => {
        saveCart([]);
        status.className = 'payment-status status-success';
        status.innerHTML = `<p>Order confirmed! Your order ID is <strong>${data.orderId}</strong>.</p>`;
      })
      .catch(() => {
        status.className = 'payment-status status-error';
        status.innerHTML = '<p>Payment failed. Please try again.</p>';
      });
  }

  document.getElementById('payment-form').addEventListener('submit', handlePayment);
}
