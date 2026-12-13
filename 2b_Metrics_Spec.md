# Metrics Specification — Offer Acceptance Rate

**Purpose:** two engineers reading this document must implement identical numbers. The VP's "72%" must be reproducible, trendable, and honest about ambiguity.

## Definition

**Offer Acceptance Rate (OAR)** = `Accepted offers ÷ Decided offers` over a rolling 90-day window, reported weekly.

### Numerator

Count of Offer records where `Status = "Accepted"` **and** `Offered On` falls within the window (rolling 90 days ending on the report date).

### Denominator

Count of Offer records where `Status ∈ {"Accepted", "Declined"}` **and** `Offered On` falls within the same window. 

**Pending offers are excluded from the denominator.** They are neither accepted nor declined; including them (as the current 26/36 = 72% does) makes the metric drift downward purely on ops latency. This is the single most important design decision: on current data, decided-only = 26/31 = **83.9%** vs 72.2% all-in.

### Edge cases (exhaustive)

| Case | Treatment |
|---|---|
| Offer Pending, decision date passed | Excluded from denominator; counted on a separate **"Stale Offers"** ops metric; triggers weekly digest after 21d |
| Offer withdrawn by us before decision (offer rescinded) | If `Status` gains a "Rescinded" value, exclude from denominator (not a candidate decision). Today no such value exists — log a data-gap note if encountered |
| Candidate accepts a different role, record never updated | Stays Pending forever → excluded by design; visible in Stale Offers metric |
| Multiple offers to same candidate (different reqs) | Counted as separate offers — each is an independent accept/decline event |
| Duplicate candidate records (known data issue F11) | Offers are counted per-offer, not per-person, so duplicates do not distort OAR. They *do* distort person-level views; noted on dashboard footnote |
| `Offered On` missing | Excluded from both numerator and denominator; counted in a data-quality counter (target: 0) |
| `Decision On` earlier than `Offered On` (impossible dates) | Excluded; counted in data-quality counter |
| Offer linked to application on a Cancelled/On-Hold req | Still counted — the candidate's decision is real regardless of req state |
| Accepted offer where application Stage ≠ "Hired" (known mismatches: none today, but F12 checked) | Counted in numerator; mismatch triggers data-quality alert |

### Time window

Rolling 90 days on `Offered On`, recomputed weekly. Rationale: 90 days covers ~2 typical decision cycles (median 10 days to decision) with enough volume for stability — with only ~36 offers/year, shorter windows are noise. Also report the trailing-12-month figure alongside for trend context.

### What the dashboard shows

- **Primary tile:** OAR (decided-only, 90-day) with weekly trend sparkline and trailing-12M comparison.
- **Secondary tile:** "Stale Offers" — count of Pending offers past 21 days. This is the honest stand-in for the old 72% denominator problem: if stale offers rise, the decided-only rate alone would flatter us.
- **Ambiguity handling:** if decided offers in the window < 10, the primary tile shows the number with a "low sample" badge rather than suppressing it; a tooltip states the n. The dashboard never shows an empty state for low n — it shows the number with its uncertainty, matching the brief.
- **Data-quality banner:** if any excluded records (missing dates, impossible dates) exceed 5% of offers, a banner says "Includes exclusions — see data quality log."

### Targets

- Baseline (current, decided-only): **83.9%** (26/31), trailing 24 months.
- Target: ≥ 90% within two quarters of shipping item 3, with the Stale Offers count driven to 0.
- Leading indicators: median offer-decision days (currently 10d), decline-reason mix.
