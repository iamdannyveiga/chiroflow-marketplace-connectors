# RapidAPI Provider Studio listing: ChiroFlow Clinic Growth API

Status: READY TO PASTE. NOT submitted (needs the owner's RapidAPI provider login).

Verify first: `python3 rapidapi/verify_rapidapi_live.py` (validates `openapi.yaml` and the Postman collection, then runs every request live).

## Listing fields

- **API name:** ChiroFlow Clinic Growth API
- **Category:** Business (secondary: Data)
- **Base URL:** `https://chiroflow.ai`
- **Short description (under 120 chars):** Free chiropractic review math, ROI modeling, market benchmarks and AI search visibility checks.
- **Long description:**
  ChiroFlow Clinic Growth API gives chiropractic clinics, marketers and local-search analysts four read-only tools through one JSON-RPC 2.0 endpoint (`POST /api/mcp`).
  1. `check_clinic_ai_visibility`: checks whether a clinic is named for its city across ChatGPT, Gemini, Google AI and Perplexity, and returns a 0 to 100 score, named competitors and site fixes (live check, up to about 60 seconds).
  2. `benchmark_chiropractic_market`: anonymized booking, show-rate, video-ad and Google Maps concentration benchmarks with sample sizes and caveats.
  3. `calculate_google_review_goal`: exact count of consecutive 5-star reviews to reach a target rating, 1-star recovery cost, and Map Pack #1 and #5 medians.
  4. `simulate_chiropractic_offer_roi`: illustrative monthly funnel (leads, booked, showed, care plans, ROAS) with a show-rate sensitivity.
  No API key needed on the origin. Rate limit 60 requests per minute per IP. Results are illustrative and not a guarantee.
- **Website:** https://chiroflow.ai/mcp
- **Terms of use:** https://chiroflow.ai/terms-of-service
- **Privacy policy:** https://chiroflow.ai/privacy-policy
- **Support / contact:** support@chiroflow.ai, https://chiroflow.ai/support, +1 (210) 988-6211, https://x.com/dannyveigatx
- **Logo:** https://chiroflow.ai/portal/icon-512.png
- **License:** MIT

## Pricing: `$0` BASIC plan

| Plan | Price | Quota | Rate limit |
|---|---|---|---|
| BASIC | $0 / month | Hard limit 1,000 requests / month (pick a quota you accept) | 60 requests / minute |

Do not add paid tiers. RapidAPI adds its own gateway key header for consumers; the origin ignores it.

## Import steps

1. RapidAPI Provider Studio (https://rapidapi.com/provider) -> **Add New API**.
2. Name, description, category as above, **Base URL** `https://chiroflow.ai`.
3. **Import** -> **OpenAPI** -> upload `openapi.yaml` (OpenAPI 3.0.3). This creates `POST /api/mcp` with all named request examples.
4. For a separate playground endpoint per tool, instead use **Import** -> **Postman Collection** -> upload `chiroflow-postman-collection.v2.1.json`. Each of the 5 requests (Check Clinic AI Visibility, Benchmark Chiropractic Market, Calculate Google Review Goal, Simulate Chiropractic Offer ROI, List Available Tools) appears as its own endpoint. All five share the path `/api/mcp`; if Studio merges them into one endpoint, keep them as named examples (the OpenAPI import already does this). UNPROVEN: Studio's merge behavior.
5. On each endpoint confirm the headers `Content-Type: application/json` and `Accept: application/json, text/event-stream` are set.
6. Add the BASIC `$0` plan, then set visibility to Public and submit.
7. Test from the RapidAPI playground: run **Calculate Google Review Goal** and expect `fiveStarReviewsNeeded: 108` for 4.5 stars / 72 reviews / target 4.8.

UNPROVEN until the import is run in Studio (Studio's own validators are not available offline).
