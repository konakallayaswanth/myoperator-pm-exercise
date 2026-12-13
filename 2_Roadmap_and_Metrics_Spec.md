# TalentFlow — 6 Engineer-Week Roadmap

Constraint: exactly 6 engineer-weeks next quarter. Every item below is tied to a number from the Findings Table. Week allocations include QA.

## What we WILL build

### 1. Pipeline Hygiene & Closure Automation — 2.5 engineer-weeks

**The number:** 105 active applications, 100% older than 100 days (median 210d); 55 of them sit on jobs already Filled and 4 on Cancelled jobs. 5 offers sit "Pending" 128–330 days, 4 with decision dates long past. *(F4, F6, F13, F14)*

**What we build:**

- Auto-close rule: applications on Filled/Cancelled reqs older than 30 days get marked Closed (reason: "Requisition Filled/Cancelled") — with a daily batch job and an undo window.
- Offer decision SLA: offers without a decision 21 days after `Offered On` (or past their `Decision On` date) get flagged in the recruiter view and digest-emailed weekly.
- Stale-pipeline filter on the main applications list: "Exclude zombie apps" toggle defaulting to on.

**Why first:** it is the cheapest item, unblocks trustworthy metrics for everything else (including the VP's own 72% number), and directly changes recruiter behavior. Every other metric on the dashboard is currently polluted by these records.

**Size check:** batch job + rule engine + one digest email + UI toggle. 2.5 weeks including QA is realistic.

### 2. Channel Performance Dashboard — 2 weeks

**The number:** Job boards: 236 apps → 3.0% hire rate. Referrals: 13 apps → 53.8%. That's an ~18× efficiency gap hidden behind a 26.9% headline. *(F1, F2)*

**What we build:**

- A per-source funnel view: applications → screened → interviewed → offers → hires, with per-stage conversion and median days-in-stage per source.
- Default cohort: trailing 2 quarters, filterable by department and req.
- The dashboard ships *after* item 1 so it reads from cleaned data — sequencing matters more than speed here.

**Why:** the VP will make another channel-integration decision next quarter. Whether we build integrations for job boards or invest in referral tooling should follow this dashboard, not a headline percentage. Note it may well tell us to build the *referral* flow, not the job-board one — that is the point.

**Size check:** 4–5 aggregate queries + one dashboard page. No new data capture. 2 weeks.

### 3. Offer Acceptance Instrumentation — 1.5 engineer-weeks

**The number:** 26/36 = 72.2% headline vs 26/31 = 83.9% decided-only. The gap is entirely untracked pending offers. *(F4, F8)*

**What we build:**

- The exact metric in the Metrics Spec below (decided-only acceptance, rolling 90 days), wired to the same dashboard.
- Structured decline-reason capture at the moment of decline (existing `Decline Reason` field, made mandatory with picklist) — currently 5 declines give us 3 "counter offer", 1 "location", 1 "compensation"; that's too thin to act on.

**Why:** the board asked for this number; it needs to be right and trending, not hand-computed.

**Size check:** one metric definition + picklist enforcement + trend view. 1.5 weeks.

**Total: 6 engineer-weeks = 2.5 + 2 + 1.5. No separate QA buffer line — QA is inside each estimate.**

## What we will NOT build (and why)

1. **Job-board integration work.** The VP asked to bring it forward. We're deferring because the number doesn't support it yet: job boards already deliver 67% of applications and only 3.0% convert to hires — the bottleneck is quality of volume, not volume. Integration adds more of the thing that isn't working. If the channel dashboard (item 2) shows integration would lift *effective* hires, we revisit next quarter. This is a "build something different" verdict, not a refusal.
2. **Referral workflow/portal.** Tempting given the 53.8% referral conversion, but with n=13 applications and zero cost data (no referral bonus spend recorded), we can't size the ROI. Also needs the cleaner data from item 1 to measure properly. Explicitly flagged as the top candidate for next quarter's budget.
3. **Candidate dedup/merge tooling.** Six duplicate-name pairs exist (~4% inflation of candidate counts), but dedup requires an identity strategy (email/phone normalization, merge UI) that can't fit in 6 weeks alongside delivery items. We log it as known debt: the dashboard notes its numbers predate dedup.
4. **Interview scheduling/no-show reduction.** 18 incomplete interviews and 10 no-shows are real but low-impact relative to the zombie-pipeline problem; scheduling integrations are expensive (calendar APIs, multi-tenant edge cases).

## Risks & trade-offs

- Auto-closing 105 applications is destructive-ish; we mitigate with the undo window and by making the rule conservative (only Filled/Cancelled reqs, >30d).
- The 72% number will move to ~84% on the new definition almost immediately — the VP needs pre-warning that this is a correction, not a regression.
- If Acme's ops team disagrees that stale pendings should auto-flag, item 3's denominator stays polluted; we'd fall back to decided-only with a caveat banner.
