#!/usr/bin/env node
// Live verifier for the ChiroFlow Make app. No mocks: every module is executed against https://chiroflow.ai/api/mcp.
// Evaluates only the IML subset used by this app: whole-string "{{parameters.x}}" and "{{body.a.b[0].c}}" paths,
// plus the exact base.imljson validity expression. It does NOT run Make's own engine.
import { readFileSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const rd = (p) => JSON.parse(readFileSync(p, "utf8"));
let failures = 0;
const ok = (m) => console.log(`  PASS ${m}`);
const bad = (m) => { failures++; console.log(`  FAIL ${m}`); };
const check = (c, m) => (c ? ok(m) : bad(m));

const SAMPLES = {
  checkClinicAiVisibility: { clinic: "Summit Spine Chiropractic", city: "Austin", state: "TX" },
  benchmarkChiropracticMarket: { specialty: "softwave" },
  calculateGoogleReviewGoal: { current_rating: 4.5, current_reviews: 72, target_rating: 4.8 },
  simulateChiropracticOfferRoi: { monthly_ad_spend: 2500, cost_per_lead: 24, booking_rate_pct: 65, show_rate_pct: 40, care_plan_close_rate_pct: 42, avg_care_plan_value: 2000, front_end_offer_price: 69 },
};

function getPath(obj, path) {
  const parts = path.replace(/\[(\d+)\]/g, ".$1").split(".").filter(Boolean);
  return parts.reduce((o, k) => (o == null ? undefined : o[k]), obj);
}
const WHOLE = /^\{\{\s*([\w.\[\]]+)\s*\}\}$/;
// Substitute whole-string expressions, preserving type, recursively. Unset optional params are dropped.
function subst(node, scope) {
  if (typeof node === "string") {
    const m = node.match(WHOLE);
    if (m) return getPath(scope, m[1]);
    if (node.includes("{{")) throw new Error(`unsupported expression: ${node}`);
    return node;
  }
  if (Array.isArray(node)) return node.map((n) => subst(n, scope));
  if (node && typeof node === "object") {
    const o = {};
    for (const [k, v] of Object.entries(node)) { const r = subst(v, scope); if (r !== undefined) o[k] = r; }
    return o;
  }
  return node;
}
function validateParams(defs, values) {
  const errs = [];
  for (const d of defs) {
    const v = values[d.name];
    if (v === undefined) { if (d.required) errs.push(`${d.name} missing`); continue; }
    if (d.type === "text" && typeof v !== "string") errs.push(`${d.name} not text`);
    if (["number", "integer"].includes(d.type) && typeof v !== "number") errs.push(`${d.name} not number`);
    if (d.type === "integer" && !Number.isInteger(v)) errs.push(`${d.name} not integer`);
    const r = d.validate || {};
    if (r.min !== undefined && v < r.min) errs.push(`${d.name} < min`);
    if (r.max !== undefined && v > r.max) errs.push(`${d.name} > max`);
    if (r.minLength !== undefined && v.length < r.minLength) errs.push(`${d.name} too short`);
    if (r.maxLength !== undefined && v.length > r.maxLength) errs.push(`${d.name} too long`);
    if (d.options && !d.options.some((o) => o.value === v)) errs.push(`${d.name} not in options`);
  }
  return errs;
}
const TYPE_OK = {
  text: (v) => v === null || typeof v === "string",
  number: (v) => v === null || typeof v === "number",
  boolean: (v) => v === null || typeof v === "boolean",
  collection: (v) => v !== null && typeof v === "object" && !Array.isArray(v),
  array: (v) => Array.isArray(v),
};
function checkSpec(fields, obj, path, errs) {
  const names = fields.map((f) => f.name);
  for (const k of Object.keys(obj)) if (!names.includes(k)) errs.push(`${path}${k}: not in interface`);
  for (const f of fields) {
    if (!(f.name in obj)) { errs.push(`${path}${f.name}: missing from output`); continue; }
    const v = obj[f.name];
    if (!TYPE_OK[f.type](v)) errs.push(`${path}${f.name}: type ${typeof v} != ${f.type}`);
    if (f.type === "collection" && f.spec && v) checkSpec(f.spec, v, `${path}${f.name}.`, errs);
    if (f.type === "array" && Array.isArray(f.spec) )
      v.forEach((it, i) => checkSpec(f.spec, it, `${path}${f.name}[${i}].`, errs));
  }
}
async function post(body) {
  const res = await fetch("https://chiroflow.ai/api/mcp", {
    method: "POST",
    headers: base.headers,
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(180000),
  });
  return { status: res.status, body: await res.json() };
}
// base.imljson response.valid is exactly "{{empty(body.error) && not(body.result.isError)}}"
const baseValid = (body) => (body.error == null) && !(body.result && body.result.isError);

const base = rd(join(here, "base.imljson"));
console.log("base.imljson / app.json");
const app = rd(join(here, "app.json"));
check(app.name === "chiroflow-clinic-growth" && app.label === "ChiroFlow Clinic Growth" && app.theme === "#0F172A" && app.language === "en" && app.audience === "public" && app.version === 1 && JSON.stringify(app.countries) === '["us"]', "app.json metadata");
check(base.baseUrl === "https://chiroflow.ai", "baseUrl is canonical apex");
check(base.headers["Accept"] === "application/json, text/event-stream" && base.headers["Content-Type"] === "application/json", "base headers");
check(base.response.valid === "{{empty(body.error) && not(body.result.isError)}}", "response.valid expression is the expected one");
check(/body\.error\.message/.test(base.response.error.message) && /body\.result\.content\[0\]\.text/.test(base.response.error.message), "error message maps body.error.message and body.result.content[0].text");

const modDir = join(here, "modules");
const mods = readdirSync(modDir).sort();
check(JSON.stringify(mods) === JSON.stringify(Object.keys(SAMPLES).sort()), `4 expected modules present (${mods.join(", ")})`);

async function runModule(name) {
  const lines = [];
  const L = console.log;
  const d = join(modDir, name);
  const meta = rd(join(d, "metadata.json"));
  const comm = rd(join(d, "communication.imljson"));
  const params = rd(join(d, "mappableParameters.imljson"));
  const iface = rd(join(d, "interface.imljson"));
  const samples = rd(join(d, "samples.imljson"));
  const out = [];
  const T = (c, m) => { out.push(`  ${c ? "PASS" : "FAIL"} ${m}`); if (!c) failures++; };
  T(meta.name === name && meta.type === "action" && meta.crud === "read" && meta.label && meta.description, "metadata.json");
  T(comm.method === "POST" && comm.url === "/api/mcp", "communication POST /api/mcp");
  const pe = validateParams(params, SAMPLES[name]);
  T(pe.length === 0, `sample parameters satisfy mappableParameters ${pe.join("; ")}`);
  const body = subst(comm.body, { parameters: SAMPLES[name] });
  T(body.jsonrpc === "2.0" && body.method === "tools/call" && typeof body.params.name === "string", `JSON-RPC payload tool=${body.params.name}`);
  const { status, body: rb } = await post(body);
  T(status === 200, `HTTP ${status}`);
  T(rb.error == null, "empty(body.error)");
  T(!(rb.result && rb.result.isError), "not(body.result.isError)");
  T(baseValid(rb) === true, "base response.valid true");
  const output = subst(comm.response.output, { body: rb });
  const errs = [];
  checkSpec(iface, output, "", errs);
  T(errs.length === 0, `output matches interface.imljson (${Object.keys(output).length} top-level keys) ${errs.slice(0, 5).join("; ")}`);
  T(typeof output.summary === "string" && output.summary.length > 0, "summary text present");
  const serrs = [];
  checkSpec(iface, samples, "", serrs);
  T(serrs.length === 0, `samples.imljson matches interface.imljson ${serrs.slice(0, 5).join("; ")}`);
  // Minimal-params call: only required params, optional ones unset (what Make sends if the user leaves them blank)
  const min = Object.fromEntries(params.filter((p) => p.required).map((p) => [p.name, SAMPLES[name][p.name]]));
  for (const p of params) if (p.default !== undefined && !(p.name in min)) min[p.name] = p.default;
  const mb = subst(comm.body, { parameters: min });
  const mr = await post(mb);
  T(mr.status === 200 && baseValid(mr.body), `required-params-only call (+defaults) valid`);
  return `[${name}]\n` + out.join("\n");
}
const results = await Promise.all(mods.filter((m) => SAMPLES[m]).map((m) => runModule(m).catch((e) => { failures++; return `[${m}]\n  FAIL exception ${e.message}`; })));
console.log(results.join("\n"));

console.log("[error mapping] invalid target_rating 5.0");
{
  const comm = rd(join(modDir, "calculateGoogleReviewGoal", "communication.imljson"));
  const b = subst(comm.body, { parameters: { current_rating: 4.6, current_reviews: 87, target_rating: 5.0 } });
  const r = await post(b);
  check(r.status === 200, "HTTP 200");
  check(baseValid(r.body) === false, "base response.valid is false for isError result");
  const msg = r.body.error?.message ?? r.body.result?.content?.[0]?.text;
  check(typeof msg === "string" && /4\.99/.test(msg), `error message surfaced: ${msg}`);
}
console.log(failures ? `\nFAILED: ${failures} check(s)` : "\nALL MAKE LIVE CHECKS PASSED");
process.exit(failures ? 1 : 0);
