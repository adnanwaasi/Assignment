// Minimal registration app for testing /verify-submission.
//   GET  /register  -> form
//   POST /register  -> inserts into the registrations table, then shows a confirmation page
// Needs DB_CONNECTION_STRING (the same variable the database MCP server uses). PORT defaults to 3000.
const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");
const { Pool } = require("pg");

const pool = new Pool({ connectionString: process.env.DB_CONNECTION_STRING });
const PORT = Number(process.env.PORT || 3000);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const page = (title, body) => `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>${esc(title)}</title>
<style>body{font-family:system-ui,sans-serif;max-width:480px;margin:40px auto;padding:0 16px}
label{display:block;margin-top:14px;font-weight:600}input,select{width:100%;padding:8px;margin-top:4px;box-sizing:border-box}
.check{display:flex;gap:8px;align-items:center;font-weight:400}.check input{width:auto}
button{margin-top:20px;padding:10px 18px}.error{color:#b00020}</style></head><body>${body}</body></html>`;

const form = (error = "") => page("Register", `
<h1>Create an account</h1>
${error ? `<p class="error" role="alert">${esc(error)}</p>` : ""}
<form method="post" action="/register">
  <label for="full_name">Full name</label>
  <input id="full_name" name="full_name" required>
  <label for="email">Email</label>
  <input id="email" name="email" type="email" required>
  <label for="company">Company</label>
  <input id="company" name="company">
  <label for="plan">Plan</label>
  <select id="plan" name="plan" required>
    <option value="">Choose a plan</option>
    <option value="free">Free</option>
    <option value="pro">Pro</option>
    <option value="team">Team</option>
  </select>
  <label for="reference">Reference code</label>
  <input id="reference" name="reference" required>
  <label class="check"><input id="newsletter" name="newsletter" type="checkbox" value="yes"> Send me product updates</label>
  <button type="submit">Register</button>
</form>`);

async function readBody(req) {
  let data = "";
  for await (const chunk of req) data += chunk;
  return Object.fromEntries(new URLSearchParams(data));
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  const send = (code, html) => { res.writeHead(code, { "content-type": "text/html; charset=utf-8" }); res.end(html); };
  try {
    if (url.pathname === "/register" && req.method === "GET") return send(200, form());
    if (url.pathname === "/register" && req.method === "POST") {
      const f = await readBody(req);
      const missing = ["full_name", "email", "plan", "reference"].filter((k) => !f[k]?.trim());
      if (missing.length) return send(400, form(`Missing required field(s): ${missing.join(", ")}`));
      const { rows } = await pool.query(
        `INSERT INTO registrations (reference, full_name, email, company, plan, newsletter)
         VALUES ($1, $2, $3, NULLIF($4, ''), $5, $6) RETURNING id`,
        [f.reference.trim(), f.full_name.trim(), f.email.trim(), (f.company || "").trim(), f.plan, f.newsletter === "yes"]
      );
      return send(200, page("Registered", `<h1>Registration received</h1>
<p>Thanks, ${esc(f.full_name)}. Your reference is <strong id="confirmation-ref">${esc(f.reference)}</strong> (record #${rows[0].id}).</p>
<p><a href="/register">Register another</a></p>`));
    }
    if (url.pathname === "/") { res.writeHead(302, { location: "/register" }); return res.end(); }
    send(404, page("Not found", "<h1>Not found</h1>"));
  } catch (e) {
    const msg = e.code === "23505" ? "That reference code has already been used." : "Something went wrong saving your registration.";
    console.error(e.message);
    send(e.code === "23505" ? 409 : 500, form(msg));
  }
});

pool.query(fs.readFileSync(path.join(__dirname, "schema.sql"), "utf8"))
  .then(() => server.listen(PORT, () => console.log(`Register app on http://localhost:${PORT}/register`)))
  .catch((e) => { console.error("Could not set up the database:", e.message); process.exit(1); });
