#!/usr/bin/env python3
"""Live verifier for the ChiroFlow RapidAPI pack. No mocks.

1. openapi.yaml: YAML parse, OpenAPI 3.0.3 structure, every $ref resolves, examples validate against schemas.
2. Postman v2.1 collection: structure, 5 named requests.
3. Executes every Postman request live against https://chiroflow.ai/api/mcp and validates the
   response against the OpenAPI schemas (check_clinic_ai_visibility included; it can take ~60s).
Stdlib + PyYAML + requests only (no jsonschema); the validator below covers the schema keywords this spec uses.
"""
import json, os, sys, copy
import requests, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
FAILS = 0
def ok(m): print(f"  PASS {m}")
def bad(m):
    global FAILS; FAILS += 1; print(f"  FAIL {m}")
def check(c, m): ok(m) if c else bad(m)

spec = yaml.safe_load(open(os.path.join(HERE, "openapi.yaml")))
SCHEMAS = spec["components"]["schemas"]

def resolve(ref):
    assert ref.startswith("#/"), ref
    node = spec
    for part in ref[2:].split("/"):
        node = node[part]
    return node

def walk_refs(node, path="$"):
    if isinstance(node, dict):
        if "$ref" in node:
            try: resolve(node["$ref"]); yield (path, node["$ref"], True)
            except (KeyError, TypeError): yield (path, node["$ref"], False)
        for k, v in node.items(): yield from walk_refs(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node): yield from walk_refs(v, f"{path}[{i}]")

def validate(schema, v, path="$"):
    """Returns list of error strings. Supports $ref, oneOf, type, nullable, enum, min/max, min/maxLength,
    properties, required, additionalProperties:false, items."""
    if "$ref" in schema: return validate(resolve(schema["$ref"]), v, path)
    if "oneOf" in schema:
        results = [validate(s, v, path) for s in schema["oneOf"]]
        n = sum(1 for r in results if not r)
        return [] if n == 1 else [f"{path}: oneOf matched {n} branches"]
    if v is None:
        return [] if schema.get("nullable") else [f"{path}: null not allowed"]
    errs = []
    t = schema.get("type")
    if t == "string" and not isinstance(v, str): return [f"{path}: expected string"]
    if t == "boolean" and not isinstance(v, bool): return [f"{path}: expected boolean"]
    if t == "integer" and (isinstance(v, bool) or not isinstance(v, int)): return [f"{path}: expected integer"]
    if t == "number" and (isinstance(v, bool) or not isinstance(v, (int, float))): return [f"{path}: expected number"]
    if t == "array" and not isinstance(v, list): return [f"{path}: expected array"]
    if t == "object" and not isinstance(v, dict): return [f"{path}: expected object"]
    if "enum" in schema and v not in schema["enum"]: errs.append(f"{path}: {v!r} not in enum")
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if "minimum" in schema and v < schema["minimum"]: errs.append(f"{path}: < minimum")
        if "maximum" in schema and v > schema["maximum"]: errs.append(f"{path}: > maximum")
    if isinstance(v, str):
        if "minLength" in schema and len(v) < schema["minLength"]: errs.append(f"{path}: too short")
        if "maxLength" in schema and len(v) > schema["maxLength"]: errs.append(f"{path}: too long")
    if isinstance(v, dict):
        props = schema.get("properties", {})
        for r in schema.get("required", []):
            if r not in v: errs.append(f"{path}.{r}: required")
        if schema.get("additionalProperties") is False:
            for k in v:
                if k not in props: errs.append(f"{path}.{k}: additional property")
        for k, s in props.items():
            if k in v: errs += validate(s, v[k], f"{path}.{k}")
    if isinstance(v, list) and "items" in schema:
        for i, it in enumerate(v): errs += validate(schema["items"], it, f"{path}[{i}]")
    return errs

print("[openapi.yaml]")
check(spec.get("openapi") == "3.0.3", "openapi: 3.0.3")
info = spec["info"]
check(bool(info.get("title")) and bool(info.get("version")), "info.title + info.version")
check(info["contact"]["email"] == "support@chiroflow.ai", "contact email support@chiroflow.ai")
check(info["license"]["name"] == "MIT", "license MIT")
check(info["termsOfService"] == "https://chiroflow.ai/terms-of-service", "termsOfService")
check([s["url"] for s in spec["servers"]] == ["https://chiroflow.ai"], "servers = canonical apex")
op = spec["paths"]["/api/mcp"]["post"]
check(bool(op.get("operationId")) and "200" in op["responses"], "POST /api/mcp operation with 200 response")
refs = list(walk_refs(spec))
check(len(refs) > 20 and all(r[2] for r in refs), f"all {len(refs)} $ref resolve" + "".join(f" BROKEN {r[0]}->{r[1]}" for r in refs if not r[2]))
for name in ("CheckClinicAiVisibilityArguments","BenchmarkChiropracticMarketArguments","CalculateGoogleReviewGoalArguments","SimulateChiropracticOfferRoiArguments"):
    check(name in SCHEMAS and name in [r["$ref"].split("/")[-1] for r in SCHEMAS["ToolCallParams"]["properties"]["arguments"]["oneOf"]], f"{name} present and in arguments oneOf")
for n in ("JsonRpcErrorResponse","JsonRpcError","ToolsListRequest","ToolsListResponse","ToolCallRequest","ToolCallResponse"):
    check(n in SCHEMAS, f"schema {n}")
exs = op["requestBody"]["content"]["application/json"]["examples"]
for tool in ("check_clinic_ai_visibility","benchmark_chiropractic_market","calculate_google_review_goal","simulate_chiropractic_offer_roi","list_tools"):
    check(tool in exs, f"named example {tool}")
for k, e in exs.items():
    if k == "invalid_target_rating":  # intentionally out of schema range: tests the tool's own error path
        continue
    errs = validate(op["requestBody"]["content"]["application/json"]["schema"], e["value"])
    check(not errs, f"example '{k}' validates against request schema {errs[:3]}")
# invalid example must fail the schema (target_rating max 4.99) but be accepted live as isError
check(bool(validate(op["requestBody"]["content"]["application/json"]["schema"], exs["invalid_target_rating"]["value"])), "invalid_target_rating example is out of schema range as intended")

print("[postman collection v2.1]")
pm = json.load(open(os.path.join(HERE, "chiroflow-postman-collection.v2.1.json")))
check(pm["info"]["schema"] == "https://schema.getpostman.com/json/collection/v2.1.0/collection.json", "info.schema v2.1.0")
names = [i["name"] for i in pm["item"]]
want = ["Check Clinic AI Visibility","Benchmark Chiropractic Market","Calculate Google Review Goal","Simulate Chiropractic Offer ROI","List Available Tools"]
check(names == want, f"5 requests {names}")
for i in pm["item"]:
    r = i["request"]
    check(r["method"] == "POST" and r["url"]["raw"] == "{{baseUrl}}/api/mcp" and r["body"]["mode"] == "raw", f"request shape: {i['name']}")
    json.loads(r["body"]["raw"])
base = next(v["value"] for v in pm["variable"] if v["key"] == "baseUrl")
check(base == "https://chiroflow.ai", "baseUrl variable canonical")

print("[live execution against https://chiroflow.ai/api/mcp]")
RESULT = {"check_clinic_ai_visibility":"CheckClinicAiVisibilityResult","benchmark_chiropractic_market":"BenchmarkChiropracticMarketResult",
          "calculate_google_review_goal":"CalculateGoogleReviewGoalResult","simulate_chiropractic_offer_roi":"SimulateChiropracticOfferRoiResult"}
ARGS = {"check_clinic_ai_visibility":"CheckClinicAiVisibilityArguments","benchmark_chiropractic_market":"BenchmarkChiropracticMarketArguments",
        "calculate_google_review_goal":"CalculateGoogleReviewGoalArguments","simulate_chiropractic_offer_roi":"SimulateChiropracticOfferRoiArguments"}
def post(body):
    hdr = {h["key"]: h["value"] for h in pm["item"][0]["request"]["header"]}
    return requests.post("https://chiroflow.ai/api/mcp", json=body, headers=hdr, timeout=180)
for i in pm["item"]:
    body = json.loads(i["request"]["body"]["raw"])
    r = post(body)
    check(r.status_code == 200, f"{i['name']}: HTTP {r.status_code}")
    d = r.json()
    check("error" not in d, f"{i['name']}: no JSON-RPC error")
    if body["method"] == "tools/list":
        tools = d["result"]["tools"]
        check(sorted(t["name"] for t in tools) == sorted(RESULT), "tools/list returns the 4 tools")
        check(not validate(SCHEMAS["ToolsListResponse"], d), "tools/list validates against ToolsListResponse")
        for t in tools:
            a = t["annotations"]
            check(a["readOnlyHint"] is True and a["destructiveHint"] is False and t.get("title"), f"{t['name']} annotations")
            # OpenAPI argument schema must agree with the live inputSchema (required set and property names)
            live, mine = t["inputSchema"], SCHEMAS[ARGS[t["name"]]]
            check(set(live["properties"]) == set(mine["properties"]) and set(live.get("required", [])) == set(mine.get("required", [])), f"{t['name']} OpenAPI arguments match live inputSchema")
        continue
    tool = body["params"]["name"]
    aerrs = validate(SCHEMAS[ARGS[tool]], body["params"]["arguments"])
    check(not aerrs, f"{tool}: request arguments valid for schema {aerrs}")
    res = d["result"]
    check(not res.get("isError"), f"{tool}: not isError")
    check(not validate(SCHEMAS["ToolCallResponse"], d), f"{tool}: response validates against ToolCallResponse")
    serrs = validate(SCHEMAS[RESULT[tool]], res["structuredContent"])
    check(not serrs, f"{tool}: structuredContent validates against {RESULT[tool]} {serrs[:3]}")
print("[live negative path]")
r = post(exs["invalid_target_rating"]["value"]).json()
check(r["result"].get("isError") is True and not validate(SCHEMAS["ToolCallResponse"], r), "invalid target 5.0 -> isError true, validates as ToolCallResponse")
print(f"\nFAILED: {FAILS} check(s)" if FAILS else "\nALL RAPIDAPI LIVE CHECKS PASSED")
sys.exit(1 if FAILS else 0)
