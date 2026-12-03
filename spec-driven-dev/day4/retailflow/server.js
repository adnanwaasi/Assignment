const express = require('express');
const path = require('path');

const app = express();
const PORT = 3000;

app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

let peakMode = false;

const products = [
  { id: 1, name: "Trail Running Shoes", price: 89.99,  emoji: "🏃", description: "Lightweight shoes built for the trail" },
  { id: 2, name: "Waterproof Jacket",   price: 129.99, emoji: "🧥", description: "Seam-sealed protection for all-day comfort" },
  { id: 3, name: "Hiking Backpack",     price: 74.99,  emoji: "🎒", description: "35L capacity with padded hip belt" },
  { id: 4, name: "Trekking Poles",      price: 49.99,  emoji: "🥾", description: "Collapsible aluminium poles with wrist straps" },
  { id: 5, name: "Merino Wool Socks",   price: 18.99,  emoji: "🧦", description: "3-pack, temperature-regulating natural fibre" },
  { id: 6, name: "Thermal Flask",       price: 34.99,  emoji: "🍶", description: "500ml double-walled stainless steel" }
];

function generateOrderId() {
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
  let id = '';
  for (let i = 0; i < 6; i++) {
    id += chars[Math.floor(Math.random() * chars.length)];
  }
  return id;
}

app.get('/api/products', (req, res) => {
  res.json(products);
});

// Simulated payment processing.
// Peak mode: never respond, hold the connection open indefinitely.
// No server-side timeout: the server always eventually responds in normal mode.
app.post('/api/checkout', (req, res) => {
  if (peakMode) {
    return;
  }
  const delay = 400 + Math.floor(Math.random() * 201); // 400-600ms
  setTimeout(() => {
    res.json({ success: true, orderId: generateOrderId() });
  }, delay);
});

app.post('/api/admin/toggle-peak', (req, res) => {
  peakMode = !peakMode;
  res.json({
    peakMode,
    message: peakMode ? 'Peak load simulation enabled' : 'Peak load simulation disabled'
  });
});

app.listen(PORT, () => {
  console.log(`RetailFlow running at http://localhost:${PORT}`);
});
