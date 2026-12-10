# ChiroFlow Clinic Growth: Make.com Custom App

Free, read-only chiropractic growth tools as four Make **Action** modules. No API key, no connection needed. Every module is one `POST https://chiroflow.ai/api/mcp` JSON-RPC 2.0 call.

| Module | Tool called | Typical latency |
|---|---|---|
| `checkClinicAiVisibility` | `check_clinic_ai_visibility` | 1 to 60 s (live multi-engine check) |
| `benchmarkChiropracticMarket` | `benchmark_chiropractic_market` | under 1 s |
| `calculateGoogleReviewGoal` | `calculate_google_review_goal` | under 1 s |
| `simulateChiropracticOfferRoi` | `simulate_chiropractic_offer_roi` | under 1 s |

Support: support@chiroflow.ai, +1 (210) 988-6211. Privacy: https://chiroflow.ai/privacy-policy. Terms: https://chiroflow.ai/terms-of-service.

## Verify before you import (live, no mocks)

```bash
node make/verify_make_live.mjs
```

It reads every module file, builds the real JSON-RPC body from sample parameters, POSTs to the live endpoint, and checks HTTP 200, `empty(body.error)`, `not(body.result.isError)`, and that the flattened output matches `interface.imljson` (including nested fields). It also checks that an invalid input (`target_rating` 5.0) is flagged invalid and its message is surfaced.

Limit: the script evaluates only the small IML subset this app uses (`{{parameters.x}}`, `{{body.a.b[0]}}`, and the one `valid` expression). It is not Make's engine. The final proof is the in-Make test run in step 5 below.

## Import: Make Developer Hub (works without any tooling)

1. Sign in at https://www.make.com/en/app-development (Developer Hub) with the Make account that will own the app.
2. **Create a new app**. Name: `chiroflow-clinic-growth`. Label: `ChiroFlow Clinic Growth`. Theme `#0F172A`, language `en`, countries `us`, audience: keep **private** until QA passes. Values are in `app.json`.
3. **Base** tab: paste `base.imljson`. Leave **Connections** empty (no auth).
4. For each folder under `modules/` click **Add module**, type **Action**, operation type **Read**, name and label from `metadata.json`, then paste:
   - `communication.imljson` into **Communication**
   - `mappableParameters.imljson` into **Mappable parameters**
   - `interface.imljson` into **Interface**
   - `samples.imljson` into **Samples**
5. Open each module's **Test** or build a scenario, run it, and confirm the output bundle shows `summary` plus the structured fields. Run `calculateGoogleReviewGoal` with target rating `5` and confirm Make shows the error message (not a crash).

## Import: VS Code Make Apps SDK extension

1. Install the **Make Apps Editor** extension, sign in with your Make API key (Make profile, API access).
2. Create a new app in the extension, then copy the contents of each file here into the matching project file (Base, Communication, Parameters/Mappable, Interface, Samples per module). The extension's local file names differ slightly from the `.imljson` names used here; the JSON content is what matters.
3. **Deploy to Make** from the extension, then test as in step 5 above.

## Public marketplace QA checklist (Make review)

- [ ] App has icon, description, and support contact (`support@chiroflow.ai`). Upload `https://chiroflow.ai/portal/icon-512.png` as the app logo.
- [ ] Every module has label, description, and a help text on every field (done in files).
- [ ] Modules return a stable output bundle with samples (done; samples are captured from live calls).
- [ ] Error handling: invalid input surfaces the API's message (done in `base.imljson`).
- [ ] No hard-coded secrets; no connection needed.
- [ ] Test every module in a real scenario on the account that owns the app, and keep screenshots of each run for the review request.
- [ ] Switch audience to `public` and submit for review from the Developer Hub. Review is by Make staff, so timing is theirs.
- [ ] Do not describe results as guarantees: the ROI module is illustrative and says so.

## Status

Files verified live from this repo. NOT imported into Make or submitted: both need the owner's authenticated Make account. UNPROVEN until step 5 is run inside Make.
