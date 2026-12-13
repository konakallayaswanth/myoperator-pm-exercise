# Memo: TalentFlow Q3 Roadmap — Acme Corp

**From:** Product
**Re:** VP People's two claims, and what 6 engineer-weeks should actually build

## Executive summary

Both of the VP's numbers check out arithmetically — but both point somewhere different than she thinks. Job boards do deliver 26.9% of hires, but referrals deliver the same 26.9% from 5% of the application volume, and job-board volume clogs the funnel. Offer acceptance is 72% only because five stale pending offers sit in the denominator; on decided offers it's 84%, and the real problem is that nobody closes offers out. We recommend spending the 6 engineer-weeks on pipeline hygiene, a channel dashboard, and acceptance instrumentation — not on job-board integration, which would scale the channel that converts worst.

## What we found

From a full pull of Acme's production base (350 applications, 300 candidates, 160 interviews, 36 offers):

**Claim 1 — job boards = 26.9% of hires.** True (7 of 26 hires), but referrals are also 7 of 26 — from just 13 applications versus job boards' 236. Job boards generate 67% of all applications at a 3.0% hire-per-application rate; referrals run 53.8%. Job-board candidates also account for 10 of 14 mid-funnel withdrawals and 6 of 10 interview no-shows. The "widest channel" framing is doing a lot of unearned work.

**Claim 2 — offer acceptance ~72%.** The 26/36 figure is real but contaminated: five offers have sat Pending for 128–330 days, four with decision dates that passed long ago. Decided-only acceptance is 83.9%, and decided offers close fast (median 10 days). The board question isn't "why do candidates decline" — it's "why does the pipeline never finish."

**The deeper issue is data hygiene, and it's systemic.** 105 "active" applications are all over 100 days old (median 210), and 55 of them sit on reqs already Filled. All 11 open reqs are past their Target Close. Six candidate names exist twice. Any dashboard built today inherits this noise — including the VP's own 72%.

## What we're doing about it (6 engineer-weeks)

1. **Pipeline hygiene & closure automation (2.5 wks):** auto-close zombie applications, offer SLA flags, stale-offer digest.
2. **Channel performance dashboard (2 wks):** per-source funnel conversion, shipped after hygiene so it reads clean data. This decides the job-board-vs-referral question with numbers, not headlines.
3. **Offer acceptance instrumentation (1.5 wks):** decided-only OAR per the attached spec, plus mandatory structured decline reasons.

**Explicitly not building:** job-board integration (scales the worst-converting channel; revisit after the dashboard), referral portal (promising at 53.8% but n=13 and no cost data — top candidate for next quarter), candidate dedup tooling (real ~4% inflation, doesn't fit this budget), scheduling/no-show features.

## Risks and open questions

The new OAR definition will restate 72% → ~84%; the VP should hear that from us first. Auto-closing 105 records is destructive-ish — mitigated with an undo window and conservative rules. Open questions for Acme: how do they want duplicates merged; is there channel spend data to compute cost-per-hire; can we get post-hire performance by source?
