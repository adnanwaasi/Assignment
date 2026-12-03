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
  const payBtn = document.getElementById('pay-btn');

  // AC1 / G2: give up waiting before the spec's 10-second limit, so the outcome
  // message is already on screen when 10 seconds have passed.
  const PAYMENT_TIME_LIMIT_MS = 9500;
  let paymentInProgress = false;

  function handlePayment(event) {
    event.preventDefault();

    // AC3 / G3: one payment request per attempt, so repeat taps are ignored.
    if (paymentInProgress) return;
    paymentInProgress = true;
    payBtn.disabled = true;

    // AC4 / G4: show elapsed waiting time, updated every second, from the tap.
    const startedAt = Date.now();
    status.className = 'payment-status';
    status.innerHTML =
      '<div class="spinner"></div>' +
      '<p>Processing payment... <span id="payment-elapsed">0</span>s</p>';
    status.style.display = 'block';
    const elapsedEl = document.getElementById('payment-elapsed');
    const ticker = setInterval(() => {
      elapsedEl.textContent = Math.floor((Date.now() - startedAt) / 1000);
    }, 1000);

    // AC1 / G2: cancel the request in the browser if the processor stays silent (C1: server unchanged).
    const controller = new AbortController();
    const timeLimit = setTimeout(() => controller.abort(), PAYMENT_TIME_LIMIT_MS);

    function endAttempt() {
      clearTimeout(timeLimit);
      clearInterval(ticker);
      paymentInProgress = false;
      payBtn.disabled = false;
    }

    fetch('/api/checkout', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ cart: getCart() }),
      signal: controller.signal
    })
      .then((res) => res.json())
      .then((data) => {
        // AC6 / G5: normal-mode confirmation unchanged.
        endAttempt();
        payBtn.disabled = true; // order placed, so nothing left to pay for
        saveCart([]);
        status.className = 'payment-status status-success';
        status.innerHTML = `<p>Order confirmed! Your order ID is <strong>${data.orderId}</strong>.</p>`;
      })
      .catch((err) => {
        endAttempt();
        if (err.name === 'AbortError') {
          // AC1, AC2: a distinct "could not be confirmed" outcome.
          // AC5: the cart is left as it is, and Pay Now works again.
          status.className = 'payment-status status-unconfirmed';
          status.innerHTML =
            '<p><strong>We couldn\'t confirm your payment.</strong></p>' +
            '<p>It may or may not have gone through. Check your email for an order confirmation before trying again. Your cart has been kept.</p>';
        } else {
          status.className = 'payment-status status-error';
          status.innerHTML = '<p>Payment failed. Please try again.</p>';
        }
      });
  }

  document.getElementById('payment-form').addEventListener('submit', handlePayment);
}
