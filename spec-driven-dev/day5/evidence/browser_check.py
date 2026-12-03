"""
RetailFlow checkout browser check (Playwright, real Chrome).

Runs the same scenario before and after the fix so the results can be compared:
  A. Peak load ON  - add Trail Running Shoes, checkout, Pay Now, tap Pay Now twice more,
                     then watch the screen for 15 s (AC1, AC2, AC3, AC4, AC5)
  B. Peak load OFF - same flow, time until the order confirmation appears (AC6)
  C. Peak load ON at 375 px wide - check the pending/outcome states fit (AC7)
  D. Network failure (request blocked in the browser) - capture the failure message (AC2 comparison)

Usage:  python3 -I browser_check.py <output-dir>
Needs the app running on http://localhost:3000 with peak load OFF at the start.
"""
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:3000"
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)


def toggle_peak(page, want_on):
    page.goto(BASE + "/")
    btn = page.locator("#toggle-peak-btn")
    label_now = page.locator("#peak-status").inner_text()
    # The page always starts showing OFF (it doesn't read server state), so we
    # track state ourselves: this script always starts and ends with peak OFF.
    btn.click()
    page.wait_for_function(
        "want => document.getElementById('peak-status').textContent === (want ? 'ON' : 'OFF')",
        arg=want_on,
    )
    return label_now


def add_item_and_go_to_checkout(page):
    page.goto(BASE + "/")
    page.evaluate("localStorage.removeItem('rf-cart')")
    page.reload()
    page.locator(".product-card", has_text="Trail Running Shoes").locator(".add-to-cart-btn").click()
    page.click("#cart-btn")
    page.click("#checkout-btn")
    page.wait_for_url("**/checkout.html")
    page.fill("#name", "Sam Shopper")
    page.fill("#email", "sam@example.com")
    page.fill("#card", "4242 4242 4242 4242")
    page.fill("#expiry", "12/28")
    page.fill("#cvv", "123")


def status_snapshot(page):
    return page.evaluate(
        """() => {
            const s = document.getElementById('payment-status');
            const b = document.getElementById('pay-btn');
            return {
                visible: s.style.display !== 'none',
                text: s.innerText.replace(/\\s+/g, ' ').trim(),
                className: s.className,
                spinner: !!s.querySelector('.spinner'),
                payDisabled: b.disabled,
                cart: localStorage.getItem('rf-cart'),
            };
        }"""
    )


def scenario_peak_on(browser, name, viewport, watch_seconds=15, extra_taps=True):
    ctx = browser.new_context(viewport=viewport)
    page = ctx.new_page()
    checkout_requests = []
    page.on("request", lambda r: checkout_requests.append(round(time.monotonic(), 3)) if r.url.endswith("/api/checkout") and r.method == "POST" else None)

    toggle_peak(page, True)
    add_item_and_go_to_checkout(page)

    t0 = time.monotonic()
    page.click("#pay-btn")
    timeline, last = [], None
    pending_overflow = None
    taps = {1.0: False, 2.0: False}
    while time.monotonic() - t0 < watch_seconds:
        elapsed = time.monotonic() - t0
        if extra_taps:
            for at in taps:
                if not taps[at] and elapsed >= at:
                    taps[at] = True
                    try:
                        page.click("#pay-btn", timeout=500, force=True)
                    except Exception as e:  # disabled button etc.
                        timeline.append({"t": round(elapsed, 2), "event": f"extra tap failed: {type(e).__name__}"})
        snap = status_snapshot(page)
        key = (snap["text"], snap["spinner"], snap["payDisabled"], snap["className"])
        if key != last:
            timeline.append({"t": round(elapsed, 2), **snap})
            last = key
        if abs(elapsed - 5) < 0.15 and not (OUT / f"{name}-5s.png").exists():
            page.screenshot(path=str(OUT / f"{name}-5s.png"), full_page=True)
            pending_overflow = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
        time.sleep(0.1)
    page.screenshot(path=str(OUT / f"{name}-{watch_seconds}s.png"), full_page=True)
    final = status_snapshot(page)
    overflow = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
    toggle_peak(page, False)
    ctx.close()
    return {
        "scenario": name,
        "viewport": viewport,
        "checkout_requests_sent": len(checkout_requests),
        "timeline": timeline,
        "final": final,
        "horizontal_overflow": overflow,
        "horizontal_overflow_while_pending": pending_overflow,
    }


def scenario_peak_off(browser):
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    add_item_and_go_to_checkout(page)
    t0 = time.monotonic()
    page.click("#pay-btn")
    page.wait_for_function("document.getElementById('payment-status').innerText.includes('order ID')", timeout=15000)
    ms = round((time.monotonic() - t0) * 1000)
    snap = status_snapshot(page)
    page.screenshot(path=str(OUT / "peak-off-confirmation.png"), full_page=True)
    ctx.close()
    return {"scenario": "peak-off", "confirmation_ms": ms, "final": snap}


def scenario_network_failure(browser):
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    add_item_and_go_to_checkout(page)
    page.route("**/api/checkout", lambda route: route.abort("internetdisconnected"))
    page.click("#pay-btn")
    page.wait_for_timeout(1500)
    snap = status_snapshot(page)
    ctx.close()
    return {"scenario": "network-failure", "final": snap}


def scenario_retry_after_unconfirmed(browser):
    """AC5: after 'could not be confirmed', the cart is kept and Pay Now works again."""
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    reqs = []
    page.on("request", lambda r: reqs.append(r.url) if r.url.endswith("/api/checkout") and r.method == "POST" else None)
    toggle_peak(page, True)
    add_item_and_go_to_checkout(page)
    page.click("#pay-btn")
    page.wait_for_selector(".status-unconfirmed", timeout=15000)
    first = status_snapshot(page)
    # the processor recovers: switch peak load off without leaving the checkout page
    page.evaluate("fetch('/api/admin/toggle-peak', {method: 'POST'})")
    page.wait_for_timeout(300)
    t0 = time.monotonic()
    page.click("#pay-btn")
    page.wait_for_function("document.getElementById('payment-status').innerText.includes('order ID')", timeout=15000)
    ms = round((time.monotonic() - t0) * 1000)
    second = status_snapshot(page)
    page.screenshot(path=str(OUT / "retry-after-unconfirmed.png"), full_page=True)
    ctx.close()
    return {"scenario": "retry-after-unconfirmed", "after_timeout": first, "retry_confirmation_ms": ms, "after_retry": second, "checkout_requests_sent": len(reqs)}


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
    results = {
        "A_peak_on_desktop": scenario_peak_on(browser, "peak-on-desktop", {"width": 1280, "height": 900}),
        "B_peak_off": scenario_peak_off(browser),
        "C_peak_on_375px": scenario_peak_on(browser, "peak-on-375px", {"width": 375, "height": 812}, watch_seconds=12, extra_taps=False),
        "D_network_failure": scenario_network_failure(browser),
        "E_retry_after_unconfirmed": scenario_retry_after_unconfirmed(browser),
    }
    browser.close()

(OUT / "results.json").write_text(json.dumps(results, indent=2))
print(json.dumps(results, indent=2))
