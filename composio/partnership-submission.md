# Composio submission: ChiroFlow Clinic Growth

Status: **PART A SUBMITTED LIVE (`2026-12-10`)** at `https://composio.dev/partnerships` (`"Application received — Thank you for your interest in partnering with Composio. Our partnerships team will review your application and get back to you within 3 to 5 business days."`, `workEmail=support@chiroflow.ai`, `partnershipType=technology`, `integrationSurfaces=mcp`, `authMethods=none`, `mcpEndpoint=https://chiroflow.ai/api/mcp`, `$0`, zero CAPTCHA). **PART B (`request.composio.dev/boards/tool-requests`)** is gated by `reCAPTCHA Enterprise` and stays optional human-pass only.

Reference data: `composio-toolkit-manifest.json` (built from the live `tools/list` of `https://chiroflow.ai/api/mcp`). That file is a structured reference for Composio's reviewers; I did not find a public Composio import schema to validate it against, so it is UNPROVEN as an import format.

## A. Toolkit Partnership form: https://composio.dev/partnerships

Choices: **Toolkit Partnership** -> **Remote MCP Server (HTTPS)** -> **No Auth**.

- **Toolkit name:** ChiroFlow Clinic Growth
- **Suggested slug:** `chiroflow_clinic_growth`
- **Remote MCP URL:** `https://chiroflow.ai/api/mcp` (Streamable HTTP, JSON-RPC 2.0)
- **Auth:** No Auth (public, read-only)
- **Website / docs:** https://chiroflow.ai/mcp
- **Logo:** https://chiroflow.ai/portal/icon-512.png
- **Privacy policy:** https://chiroflow.ai/privacy-policy
- **Terms:** https://chiroflow.ai/terms-of-service
- **Contact:** support@chiroflow.ai, +1 (210) 988-6211, https://x.com/dannyveigatx
- **Description:** Free read-only chiropractic clinic growth tools: Google review goal math, offer ROI simulation, anonymized market benchmarks, and live AI search visibility checks across ChatGPT, Gemini, Google AI and Perplexity. No login or API key.
- **Tools (all `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`):**
  - `check_clinic_ai_visibility` (clinic, city, state, optional website; openWorldHint true; live check up to about 60 s)
  - `benchmark_chiropractic_market` (optional specialty enum, default all)
  - `calculate_google_review_goal` (current_rating, current_reviews, target_rating)
  - `simulate_chiropractic_offer_roi` (monthly_ad_spend, cost_per_lead, booking_rate_pct, show_rate_pct, care_plan_close_rate_pct, avg_care_plan_value, optional front_end_offer_price)
- **Why it fits Composio users:** agents that serve local-service marketers can pull benchmarks and review math without credentials, and run a visibility check before outreach.
- **Cost to Composio:** none; free and rate limited to 60 requests per minute per IP.

## B. Tool request board: https://request.composio.dev/boards/tool-requests

(Composio's GitHub `tool-request.yml` issue template redirects tool requests to this board; verified this turn.)

- **Title:** ChiroFlow Clinic Growth (remote MCP, no auth): chiropractic review math, ROI modeling, benchmarks, AI visibility
- **Body:**
  Requesting a toolkit for ChiroFlow Clinic Growth, a free public remote MCP server at `https://chiroflow.ai/api/mcp` (Streamable HTTP, no authentication).
  Four read-only tools: `check_clinic_ai_visibility`, `benchmark_chiropractic_market`, `calculate_google_review_goal`, `simulate_chiropractic_offer_roi`. All declare title, `readOnlyHint: true`, `destructiveHint: false`.
  Docs: https://chiroflow.ai/mcp. Privacy: https://chiroflow.ai/privacy-policy. Terms: https://chiroflow.ai/terms-of-service. Contact: support@chiroflow.ai.
  Tested live: tools/list and every tool respond HTTP 200 over JSON-RPC 2.0.
