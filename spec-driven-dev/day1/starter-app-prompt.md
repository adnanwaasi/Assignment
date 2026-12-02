# RetailFlow starter app: setup prompt (input)

Transcribed from the course setup file. **Text in `[square brackets]`** was cut off at the right edge of the screen in the photos. Those parts are best-guess completions, listed under [Unclear in the photos](#unclear-in-the-photos) below.

---

```text
Create a Node.js application called RetailFlow — a simple e-commerce training project. Generate all files listed below, then display the complete file structure and ru[n instructions.]

PROJECT STRUCTURE:
retailflow/
  package.json
  server.js
  public/
    index.html
    checkout.html
    style.css
    app.js

---

package.json
- name: "retailflow", version: "1.0.0"
- dependencies: { "express": "^4.18.0" }
- scripts: { "start": "node server.js" }

---

server.js — Express server on port 3000
- Serve static files from /public
- In-memory variable: let peakMode = false
- GET /api/products — return this exact array of 6 products:
  [
    { id: 1, name: "Trail Running Shoes", price: 89.99,  emoji: "🏃", description: "Lightweight shoes built for the trail" },
    { id: 2, name: "Waterproof Jacket",   price: 129.99, emoji: "🧥", description: "Seam-sealed protection for all-day comfort" },
    { id: 3, name: "Hiking Backpack",     price: 74.99,  emoji: "🎒", description: "35L capacity with padded hip belt" },
    { id: 4, name: "Trekking Poles",      price: 49.99,  emoji: "🥾", description: "Collapsible aluminium poles with wrist straps" },
    { id: 5, name: "Merino Wool Socks",   price: 18.99,  emoji: "🧦", description: "3-pack, temperature-regulating natural fibre" },
    { id: 6, name: "Thermal Flask",       price: 34.99,  emoji: "🍶", description: "500ml double-walled stainless steel" }
  ]
- POST /api/checkout — simulate payment processing:
  If peakMode is true: do not respond at all — return immediately without calling res.json(). Hold the connection open indefinitely. The fetch will never resolve unl[ess the client aborts it.]
  Otherwise: wait 400-600ms, then respond { success: true, orderId }
  orderId = 6 random uppercase alphanumeric characters
  Do NOT add any server-side timeout — the server always eventually responds
- POST /api/admin/toggle-peak — toggle peakMode, return { peakMode, message }

---

public/style.css — clean minimal design
- Font: system-ui, -apple-system, sans-serif
- Background: #f8fafc; cards: white; accent: #0ea5e9
- Nav bar: white background, border-bottom, padding 0 1.5rem, height 56px, flex, space-between, align-items center
- Logo text: font-weight 700, font-size 1.1rem, color #0f172a
- Cart icon button: background none, border none, cursor pointer, position relative
- Cart badge: absolute, top -6px, right -6px, background #0ea5e9, color white, border-radius 50%, font-size 0.65rem, width 18px, height 18px, display flex, align-ite[ms center, justify-content center]
- Simulation bar: background #fef9c3, border-bottom 1px solid #fde047, padding 0.4rem 1.5rem, font-size 0.8rem, display flex, align-items center, gap 0.75rem
- Simulation toggle button: background white, border 1px solid #fde047, border-radius 6px, padding 0.2rem 0.75rem, font-size 0.8rem, cursor pointer
- Peak active state: simulation bar background #fef08a, toggle button background #fde047
- Main content: max-width 1100px, margin 0 auto, padding 2rem 1.5rem
- Product grid: display grid, grid-template-columns repeat(auto-fill, minmax(220px, 1fr)), gap 1.25rem
- Product card: background white, border-radius 12px, box-shadow 0 1px 3px rgba(0,0,0,0.08), padding 1.25rem, display flex, flex-direction column, gap 0.75rem
- Product emoji: font-size 2.5rem, text-align center
- Product name: font-weight 600, font-size 0.95rem, color #0f172a
- Product price: font-weight 700, font-size 1.05rem, color #0ea5e9
- Product description: font-size 0.85rem, color #64748b, line-height 1.5, flex 1
- Add to Cart button: background #0ea5e9, color white, border none, border-radius 8px, padding 0.6rem, font-size 0.88rem, font-weight 600, cursor pointer, width 100%
- Add to Cart button hover: background #0284c7
- Cart panel: position fixed, right 0, top 56px, width 320px, height calc(100vh - 56px), background white, box-shadow -2px 0 12px rgba(0,0,0,0.08), transform transla[teX(100%), transition transform 0.25s ease, display flex, flex-direction column]
- Cart panel open: transform translateX(0)
- Cart header: padding 1rem 1.25rem, border-bottom 1px solid #e2e8f0, display flex, justify-content space-between, align-items center
- Cart items: flex 1, overflow-y auto, padding 1rem 1.25rem
- Cart item: display flex, justify-content space-between, padding 0.5rem 0, border-bottom 1px solid #f1f5f9, font-size 0.9rem
- Cart total: padding 1rem 1.25rem, border-top 2px solid #e2e8f0, font-weight 700
- Checkout button: background #0ea5e9, color white, border none, border-radius 8px, padding 0.85rem, font-size 0.95rem, font-weight 600, cursor pointer, width 100%
- Checkout page: max-width 540px, margin 2rem auto, padding 0 1.5rem
- Checkout card: background white, border-radius 12px, box-shadow 0 2px 8px rgba(0,0,0,0.08), padding 1.75rem
- Form label: display block, font-size 0.85rem, font-weight 600, color #475569, margin-bottom 0.3rem
- Form input: width 100%, padding 0.65rem 0.85rem, border 1.5px solid #e2e8f0, border-radius 8px, font-size 0.95rem, margin-bottom 1rem
- Form input focus: border-color #0ea5e9, outline none
- Form row (expiry + cvv): display grid, grid-template-columns 1fr 1fr, gap 1rem
- Pay Now button: background #0ea5e9, color white, border none, border-radius 8px, padding 0.9rem, font-size 1rem, font-weight 600, cursor pointer, width 100%, margi[n-top 0.5rem]
- Payment status div: margin-top 1rem, padding 0.9rem, border-radius 8px, text-align center, font-size 0.9rem
- Spinner: width 32px, height 32px, border 3px solid #e2e8f0, border-top-color #0ea5e9, border-radius 50%, animation spin 0.8s linear infinite, margin 0 auto 0.5re[m]
- @keyframes spin: from transform rotate(0deg) to transform rotate(360deg)
- Success status: background #ecfdf5, color #065f46
- Error status: background #fef2f2, color #991b1b

---

public/index.html — product listing page
- DOCTYPE html, lang en
- Title: RetailFlow
- Link to style.css
- Simulation bar: div.sim-bar with id="sim-bar", span "Peak load:", span#peak-status "OFF", button#toggle-peak-btn "Enable Peak Load"
- Nav: nav.navbar with span.logo "RetailFlow" and button#cart-btn (shopping_cart icon + span#cart-count badge showing 0)
- Main: div.main-content with h2 "Our Products" and div#product-grid.product-grid (empty, filled by JS)
- Cart panel: div#cart-panel.cart-panel with header (h3 "Your Cart" + button#close-cart "x"), div#cart-items (empty, filled by JS), div.cart-footer (div[#cart-total + button#checkout-btn "Checkout"])
- Script tag loading app.js

---

public/checkout.html — checkout page
- DOCTYPE html, lang en
- Title: Checkout — RetailFlow
- Link to style.css
- Nav bar: same as index.html but logo links back to index.html with a back arrow
- Main: div.main-content
  - h2 "Checkout"
  - div#order-summary (populated by JS from localStorage)
  - div.checkout-card with:
    - h3 "Payment Details"
    - form#payment-form:
      label + input#name (type text, placeholder "Full name", required)
      label + input#email (type email, placeholder "you@example.com", required)
      label + input#card (type text, placeholder "4242 4242 4242 4242", maxlength 19)
      div.form-row:
        div: label + input#expiry (type text, placeholder "MM/YY", maxlength 5)
        div: label + input#cvv (type text, placeholder "CVV", maxlength 3)
      button#pay-btn type submit "Pay Now"
  - div#payment-status style="display:none"
- Script tag loading app.js

IMPORTANT — intentional issues in checkout (do not fix — training exercise):
  1. The fetch to /api/checkout has no AbortController and no timeout
  2. The Pay Now button is not disabled after the first click
  3. During processing, show spinner + text "Processing payment..." with no elapsed time
  4. On success: show order confirmation message and clear localStorage cart
  5. On network error only: show "Payment failed. Please try again."
  [lines 122–124 not visible in the photos]

---

public/app.js — client-side logic
Cart helpers (used on both pages):
  - getCart(): return JSON.parse(localStorage.getItem('rf-cart') || '[]')
  - saveCart(cart): localStorage.setItem('rf-cart', JSON.stringify(cart))
  - addToCart(product): get cart, find existing item and increment qty or push new, save
  - getCartTotal(cart): sum of item.price * item.quantity

On index.html (detect by checking for element with id 'product-grid'):
  - Fetch GET /api/products, render each product as a card with Add to Cart button
  - addToCart button click: call addToCart(product), updateCartDisplay()
  - updateCartDisplay(): update cart-count badge, render cart items list, update cart total
  - cart-btn click: toggle 'open' class on cart-panel
  - close-cart click: remove 'open' class from cart-panel
  - checkout-btn click: if cart empty show alert, else window.location = 'checkout.html'
  - toggle-peak-btn click: POST /api/admin/toggle-peak, update peak-status text and button label and sim-bar class

On checkout.html (detect by checking for element with id 'payment-form'):
  - Render order summary from getCart() into #order-summary
  - If cart is empty redirect to index.html
  - payment-form submit handler (handlePayment):
      event.preventDefault()
      Show spinner in #payment-status: innerHTML = '<div class="spinner"></div><p>Processing payment...</p>'
      payment-status style.display = 'block'
      fetch POST /api/checkout with body JSON.stringify({ cart: getCart() }), headers Content-Type application/json
      On success response: clear cart, show confirmation with orderId
      On catch (network error only): show error message
      No timeout, no AbortController, pay-btn not disabled

---

After creating all files, output:
  1. List of all files created
  2. Run instructions: npm install then npm start
  3. URL to open: http://localhost:3000
  4. How to trigger the bug: click Enable Peak Load in the yellow bar, add any product to cart, click Checkout and attempt payment — the spinner will run inde[finitely.]
```

---

## Unclear in the photos

| Where | What's missing | Completion used above |
|-------|----------------|-----------------------|
| Line 1 | End of the first sentence | "…and run instructions." |
| `POST /api/checkout` | End of "The fetch will never resolve unl…" | "…unless the client aborts it." |
| Products `emoji` values | Emojis were too small to read reliably | 🏃 🧥 🎒 🥾 🧦 🍶 (ids 4 and 6 are the least certain) |
| Lines 40–41 | Hidden behind the scroll bar | Probably blank / `---` |
| CSS: cart badge | End of "align-ite…" | `align-items center, justify-content center` |
| CSS: cart panel | End of "transform transla…" | `translateX(100%)`, plus a transition and column flex |
| CSS: Pay Now / spinner | End of "margi…" / "0.5re…" | `margin-top 0.5rem` / `0.5rem` |
| `index.html` cart footer | End of "div.cart-footer (div…" | `#cart-total` + `button#checkout-btn "Checkout"` |
| Intentional issues | Lines 122–124 | Not visible: item 5 partly visible, anything after it missing |
| Last line | End of "…will run inde…" | "…indefinitely." |
