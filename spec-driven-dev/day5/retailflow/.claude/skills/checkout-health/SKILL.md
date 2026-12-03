---
name: checkout-health
description: Reports RetailFlow checkout response time in milliseconds against the Acceptance Criteria threshold in project-spec.md (AC6, 3000 ms) and gives a Passed or Failed verdict. Use when the user runs /checkout-health or asks whether checkout meets the spec.
allowed-tools: Bash(curl:*)
---

# checkout-health

A repeatable diagnostic for **US-01**. It times the RetailFlow checkout endpoint and judges the result against the threshold in `project-spec.md`, not against what seems reasonable.

## Output

Produce **exactly** this plain-text report, in a fenced `text` block, with every line present and nothing before or after it except the one-line note described in step 7:

```text
checkout-health report
Endpoint:        POST http://localhost:3000/api/checkout
Runs:            3
Response times:  <r1> ms, <r2> ms, <r3> ms
Slowest:         <max> ms
Threshold:       3000 ms
Source:          AC6 (project-spec.md): "With peak load off, a payment shows the order confirmation with an order ID within 3 seconds, and the cart is empty afterwards."
Order IDs:       <id1>, <id2>, <id3>
Verdict:         Passed | Failed
Errors:          none | <what went wrong>
```

- **Response times:** whole milliseconds, from sending the request to receiving the full response. Use `no response` for a run that hit the 10-second cap.
- **Threshold:** `3000 ms`. It comes from **AC6** in `project-spec.md`, quoted on the `Source:` line. Copy that quote exactly as shown.
- **Verdict:** `Passed` only if all three runs returned HTTP 200 with `"success": true` and a 6-character order ID, **and** the slowest run is **under** 3000 ms. Anything else is `Failed`.
- **Errors:** `none`, or one short line per problem (for example `run 2: no response within 10000 ms`).
- **Scope:** the skill measures the **server's** checkout response, which is the part of AC6 a script can time. "The cart is empty afterwards" is checked in the browser, not here.

## Steps

Follow these in order. Don't change the URL, payload, number of runs or threshold.

1. **Run this exact command 3 times, one after another** (not in parallel). Each run sends one checkout with one product:

   ```bash
   curl -sS -o /tmp/checkout-health-body.json \
     -w '%{http_code} %{time_total}\n' \
     --max-time 10 \
     -X POST http://localhost:3000/api/checkout \
     -H 'Content-Type: application/json' \
     -d '{"cart":[{"id":1,"name":"Trail Running Shoes","price":89.99,"quantity":1}]}' \
     ; echo "exit=$?"; cat /tmp/checkout-health-body.json
   ```

2. **Read each run's result:**
   - The `-w` line gives `<HTTP status> <seconds>`. Multiply the seconds by 1000 and round to the nearest whole number to get **milliseconds**.
   - The response body should be JSON like `{"success":true,"orderId":"K3J9QZ"}`. Record the `orderId`.
   - `exit=28` means no response within 10 seconds. Record `no response`, and add `run N: no response within 10000 ms (peak load may be on)` to Errors.
   - `exit=7` means connection refused. **Stop**, report `Verdict: Failed` with `Errors: app not running on localhost:3000 (start it with npm start)`, and fill the other lines with `-`.
   - Any other non-zero exit, a non-200 status, `"success"` not `true`, or a missing or wrong-length `orderId` is an error for that run. Describe it in one line.
3. **Find the slowest run.** Take the largest of the three millisecond values. A `no response` run counts as slowest, so write `Slowest: no response (> 10000 ms)`.
4. **Compare against the threshold:** is the slowest value **< 3000 ms**? Combine that with the step 2 checks to decide `Passed` or `Failed`, using the rule in **Output**.
5. **Fill in the report template** from **Output**, exactly as written, with the values from steps 2–4.
6. **Don't change the app state.** Never call `/api/admin/toggle-peak` or edit any files. If peak load looks like it's on (any `no response`), say so in Errors and let the user switch it off.
7. After the block, add **one line**: `Pre-fix baseline` if the spec's Change Log has no Part 4 entry yet, otherwise `Post-fix check`. Add nothing else.

## Input

- **Run it with:** `/checkout-health` in Claude Code's chat.
- **Arguments:** none. URL, payload, number of runs and threshold are fixed above, so every run is comparable.
- **Before running:** start the RetailFlow app with `npm start` in the project directory, with **peak load off**. With peak load on, the server never answers checkout, so every run hits the 10-second cap and the verdict is `Failed`.

## Test Result

Pre-fix baseline, peak load **off**, 2026-12-03, running RetailFlow starter app (`npm start`). The skill's Steps were followed exactly: the same `curl` command, 3 runs, one after another.

```text
checkout-health report
Endpoint:        POST http://localhost:3000/api/checkout
Runs:            3
Response times:  479 ms, 429 ms, 404 ms
Slowest:         479 ms
Threshold:       3000 ms
Source:          AC6 (project-spec.md): "With peak load off, a payment shows the order confirmation with an order ID within 3 seconds, and the cart is empty afterwards."
Order IDs:       GBTYZR, O3LWBR, 6IFZO1
Verdict:         Passed
Errors:          none
```
Pre-fix baseline

Raw results: `200 0.478875` / `200 0.428754` / `200 0.403614`, all `exit=0` with `{"success":true,…}`. Normal-mode checkout already meets AC6. The broken part of US-01 is peak mode, where the server never answers. The skill deliberately doesn't run in peak mode (that's AC1, checked in the browser in Part 4).
