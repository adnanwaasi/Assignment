// Test harness: runs the /verify-submission SKILL.md steps against the REAL MCP servers
// (Playwright MCP + Postgres MCP) over stdio, logs every tool call, and writes the four-section report.
// The point is to prove that the skill's tool sequence works without Claude Code in the loop.
//
// Usage:  DB_CONNECTION_STRING=... node run-skill-steps.mjs <form-url> <REF> [--chrome /path/to/chrome]
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const [FORM_URL, REF] = process.argv.slice(2);
const chromeIdx = process.argv.indexOf("--chrome");
const CHROME = chromeIdx > 0 ? process.argv[chromeIdx + 1] : null;
const log = [];
const out = [];
const p = (s = "") => out.push(s);

// ---------- Step 1: parse arguments ----------
if (!/^https?:\/\//.test(FORM_URL || "") || !/^[A-Za-z0-9_-]{1,64}$/.test(REF || "")) {
  console.log("Usage: /verify-submission <form-url> <test-reference>");
  process.exit(1);
}

async function connect(name, command, args) {
  const c = new Client({ name: `verify-${name}`, version: "1.0.0" });
  await c.connect(new StdioClientTransport({ command, args, env: process.env, stderr: "ignore" }));
  return c;
}
const pwArgs = ["playwright-mcp", "--headless", "--isolated"];
if (CHROME) pwArgs.push("--executable-path", CHROME, "--no-sandbox");
const pw = await connect("playwright", "npx", pwArgs);
const db = await connect("database", "npx", ["mcp-server-postgres", process.env.DB_CONNECTION_STRING]);

async function call(client, server, tool, args, action) {
  const r = await client.callTool({ name: tool, arguments: args });
  const text = (r.content || []).map((c) => c.text || "").join("\n");
  log.push({ server, tool, action, args, isError: !!r.isError, text });
  return { text, isError: !!r.isError };
}
const sql = async (q, action) => {
  const r = await call(db, "database", "query", { sql: q }, action);
  if (r.isError) throw new Error(`database query failed: ${r.text}`);
  return JSON.parse(r.text);
};
const lit = (s) => `'${String(s).replace(/'/g, "''")}'`;
const ident = (s) => `"${String(s).replace(/"/g, '""')}"`;

let verdict, verdictWhy, rows = [], table = null, refCol = null, fields = [], afterSubmit = "", stepsLog;

// ---------- Step 2: pre-flight database check ----------
const tables = await sql(
  `SELECT table_schema, table_name FROM information_schema.tables
   WHERE table_type='BASE TABLE' AND table_schema NOT IN ('pg_catalog','information_schema') ORDER BY 1,2;`,
  "List tables"
);
const refCandidates = await sql(
  `SELECT table_schema, table_name, column_name FROM information_schema.columns
   WHERE table_schema NOT IN ('pg_catalog','information_schema')
     AND data_type IN ('text','character varying','character')
     AND (column_name ILIKE '%reference%' OR column_name ILIKE '%ref%' OR column_name ILIKE '%code%')
   ORDER BY 1,2,3;`,
  "Find reference columns"
);
let preExisting = null;
for (const c of refCandidates) {
  const [{ count }] = await sql(
    `SELECT COUNT(*) FROM ${ident(c.table_schema)}.${ident(c.table_name)} WHERE ${ident(c.column_name)} = ${lit(REF)};`,
    `Pre-flight: is ${REF} already in ${c.table_name}.${c.column_name}?`
  );
  if (Number(count) > 0) preExisting = c;
}

if (preExisting) {
  verdict = "NEEDS INVESTIGATION";
  verdictWhy = `Reference \`${REF}\` already exists in \`${preExisting.table_name}.${preExisting.column_name}\` before this test ran, so a submission could not prove anything. The form was **not** submitted. Rerun with a new, unused reference.`;
} else {
  // ---------- Step 3: fill and submit with Playwright ----------
  await call(pw, "playwright", "browser_navigate", { url: FORM_URL }, `Open ${FORM_URL}`);
  const snap = (await call(pw, "playwright", "browser_snapshot", {}, "Read form fields")).text;

  const lines = snap.split("\n");
  let submitRef = null;
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/- (textbox|combobox|checkbox|radio) "([^"]+)"[^\[]*(?:\[[^\]]*\]\s*)*?\[ref=(e\d+)\]/);
    if (m) {
      const [, type, label, ref] = m;
      const L = label.toLowerCase();
      let value;
      if (type === "combobox") {
        const opts = [];
        for (let j = i + 1; j < lines.length && /^\s+- option /.test(lines[j]); j++) opts.push(lines[j].match(/option "([^"]+)"/)[1]);
        value = opts.find((o) => !/^(choose|select|--|please)/i.test(o)) ?? opts[0];
      } else if (type === "checkbox") value = "true";
      else if (/reference|\bref\b|code/.test(L)) value = REF;
      else if (/name/.test(L)) value = `Test User ${REF}`;
      else if (/e-?mail/.test(L)) value = `${REF.toLowerCase()}@example.test`;
      else if (/company|organi[sz]ation/.test(L)) value = `Verify Co ${REF}`;
      else if (/phone/.test(L)) value = "+15550100";
      else value = REF;
      fields.push({ label, type, ref, value, isRef: /reference|\bref\b|code/.test(L) && type === "textbox" });
    }
    const b = lines[i].match(/- button "([^"]*(submit|register|sign up|send|save)[^"]*)" .*\[ref=(e\d+)\]/i);
    if (b) submitRef = { label: b[1], ref: b[3] };
  }

  await call(pw, "playwright", "browser_fill_form",
    { fields: fields.map((f) => ({ target: f.ref, name: f.label, type: f.type, value: f.value })) },
    `Fill ${fields.length} fields`);
  await call(pw, "playwright", "browser_click", { element: `${submitRef.label} button`, target: submitRef.ref }, `Click "${submitRef.label}"`);
  const resultSnap = (await call(pw, "playwright", "browser_snapshot", {}, "Read page after submit")).text;
  const heading = resultSnap.match(/heading "([^"]+)"/)?.[1] ?? "(no heading)";
  // Text of the first paragraph: join its "- text:" / "- strong:" children
  const sLines = resultSnap.split("\n");
  const pi = sLines.findIndex((l) => /- paragraph/.test(l));
  let para = "";
  if (pi >= 0) {
    const indent = sLines[pi].search(/\S/);
    for (let j = pi + 1; j < sLines.length && sLines[j].search(/\S/) > indent; j++) {
      const m = sLines[j].match(/:\s*(.+)$/);
      if (m && !/\/url:/.test(sLines[j])) para += " " + m[1].replace(/^"|"$/g, "");
    }
    para = para.trim();
  }
  const alert = resultSnap.match(/alert[^:]*:\s*(.+)/)?.[1]?.trim();
  afterSubmit = alert ? `Error shown: "${alert}"` : `Heading "${heading}"${para ? `: "${para}"` : ""}`;
  await call(pw, "playwright", "browser_close", {}, "Close browser");

  // ---------- Step 4: find the persisted record ----------
  for (const c of refCandidates) {
    const r = await sql(
      `SELECT * FROM ${ident(c.table_schema)}.${ident(c.table_name)} WHERE ${ident(c.column_name)} = ${lit(REF)};`,
      `Look up ${c.table_name}.${c.column_name} = '${REF}'`
    );
    if (r.length) { rows = r; table = `${c.table_schema}.${c.table_name}`; refCol = c.column_name; break; }
  }

  // ---------- Step 5: compare submitted vs stored ----------
  let colTypes = {};
  if (table) {
    const [schema, tname] = table.split(".");
    for (const c of await sql(
      `SELECT column_name, data_type FROM information_schema.columns WHERE table_schema=${lit(schema)} AND table_name=${lit(tname)} ORDER BY ordinal_position;`,
      `Read ${table} column types`
    )) colTypes[c.column_name] = c.data_type;
  }
  const row = rows[0] || {};
  const used = new Set(["id", "created_at", "updated_at"]);
  const norm = (v) => String(v ?? "").trim().toLowerCase();
  for (const f of fields) {
    let col = null;
    if (f.isRef && refCol) col = refCol;
    const snake = f.label.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
    if (!col && snake in row && !used.has(snake)) col = snake;
    if (!col) col = f.label.toLowerCase().split(/[^a-z0-9]+/).find((w) => w in row && !used.has(w)) || null;
    if (!col && f.type === "checkbox") {
      const bools = Object.keys(colTypes).filter((c) => colTypes[c] === "boolean" && !used.has(c));
      if (bools.length === 1) col = bools[0];
    }
    if (col) used.add(col);
    f.col = col;
    f.stored = col ? row[col] : undefined;
    if (!col) f.result = "Not stored";
    else if (f.type === "checkbox") f.result = (["true", "t", "1", "yes"].includes(norm(f.stored)) === (f.value === "true")) ? "Match" : "Mismatch";
    else f.result = norm(f.value) === norm(f.stored) ? "Match" : "Mismatch";
  }

  const matches = fields.filter((f) => f.result === "Match").length;
  const mism = fields.filter((f) => f.result === "Mismatch").length;
  const notStored = fields.filter((f) => f.result === "Not stored").length;
  if (!rows.length) { verdict = "FAIL"; verdictWhy = `No record with reference \`${REF}\` was found in the database, so the submission was not saved.`; }
  else if (mism) { verdict = "FAIL"; verdictWhy = `The record was saved, but ${mism} field(s) were stored with different values than were submitted.`; }
  else if (rows.length > 1 || notStored || alert) { verdict = "NEEDS INVESTIGATION"; verdictWhy = `Partial match: ${[rows.length > 1 && `${rows.length} rows matched`, notStored && `${notStored} field(s) not stored`, alert && "the page showed an error"].filter(Boolean).join("; ")}.`; }
  else { verdict = "PASS"; verdictWhy = `Exactly one record with reference \`${REF}\` was found in \`${table}\`, and all ${matches} submitted fields match the stored values.`; }
  fields.summary = `${matches} of ${fields.length} fields match.`;
}

// ---------- Step 6: report ----------
const esc = (v) => String(v).replace(/\|/g, "\\|").replace(/\n/g, " ");
p(`# Submission Verification Report`);
p(`**Form:** ${FORM_URL}  ·  **Test reference:** ${REF}  ·  **Run at:** ${new Date().toISOString()}`);
p();
p(`## 1. Submission Steps Taken`);
p(`| # | Server | Tool | Action | Result |`);
p(`|---|--------|------|--------|--------|`);
log.forEach((l, i) => {
  let res = l.isError ? "error" : "ok";
  if (l.tool === "query") { try { const j = JSON.parse(l.text); res = `${j.length} row(s)${j.length === 1 && "count" in j[0] ? `, count = ${j[0].count}` : ""}`; } catch {} }
  p(`| ${i + 1} | ${l.server} | \`${l.tool}\` | ${esc(l.action)} | ${res} |`);
});
p();
if (fields.length) {
  p(`**Fields submitted**`);
  p(`| Field (label) | Type | Snapshot ref | Value submitted |`);
  p(`|---------------|------|--------------|-----------------|`);
  for (const f of fields) p(`| ${esc(f.label)} | ${f.type} | ${f.ref} | \`${esc(f.value)}\` |`);
  p();
  p(`**Page after submit:** ${afterSubmit}`);
} else p(`**Form not submitted:** the pre-flight check stopped the run.`);
p();
p(`## 2. Database Record Found`);
if (rows.length) {
  p(`**Table:** \`${table}\`  ·  **Matched on:** \`${refCol} = '${REF}'\`  ·  **Rows:** ${rows.length}`);
  p();
  p(`| Column | Value |`);
  p(`|--------|-------|`);
  for (const [k, v] of Object.entries(rows[0])) p(`| \`${k}\` | \`${esc(v === null ? "NULL" : v)}\` |`);
} else p(preExisting ? `Not checked after submission (pre-flight stopped the run). The pre-existing record is in \`${preExisting.table_name}.${preExisting.column_name}\`.` : `**Not found**`);
p();
p(`## 3. Field Validation`);
if (fields.length && rows.length) {
  p(`| Field | Submitted | Stored (column) | Result |`);
  p(`|-------|-----------|-----------------|--------|`);
  for (const f of fields) p(`| ${esc(f.label)} | \`${esc(f.value)}\` | ${f.col ? `\`${esc(f.stored)}\` (\`${f.col}\`)` : "n/a"} | **${f.result}** |`);
  p();
  p(`**Summary:** ${fields.summary}`);
} else p(`Not applicable: there is no record to compare against.`);
p();
p(`## 4. Verdict`);
p(`**${verdict}**: ${verdictWhy}`);

const raw = log.map((l, i) => `### ${i + 1}. ${l.server} → ${l.tool}\nArgs: \`${JSON.stringify(l.args)}\`\n\n~~~~\n${l.text.slice(0, 1500)}\n~~~~`).join("\n\n");
console.log(JSON.stringify({ report: out.join("\n"), raw }));
await pw.close(); await db.close();
