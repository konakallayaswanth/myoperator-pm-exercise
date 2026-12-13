"""
TalentFlow x Acme - metric verification script.
Re-derives every number quoted in the Findings Table, Roadmap and Memo
from the raw Airtable JSON exports in raw_data/.

Usage:  python3 verify_metrics.py
Assumes data files in raw_data/ (Applications.json, Candidates.json, Offers.json,
Job_Openings.json, Interviews.json, Departments.json, People.json).
"""
import json
from datetime import date
from collections import Counter

DATA = "raw_data"
def load(t):
    return json.load(open(f"{DATA}/{t}.json"))

def d(s):
    return date.fromisoformat(s) if s else None

apps = load("Applications"); cands = load("Candidates"); offers = load("Offers")
jobs = load("Job_Openings"); ivs = load("Interviews")
job_by_id = {j["id"]: j["fields"] for j in jobs}
cand_by_id = {c["id"]: c["fields"] for c in cands}
app_by_id = {a["id"]: a["fields"] for a in apps}
TODAY = date(2026, 12, 13)

def sec(title): print(f"\n=== {title} ===")

# ---- Claim 1: job board hire share ----
sec("CLAIM 1: hire share by source")
hired = [a for a in apps if a["fields"].get("Stage") == "Hired"]
src = Counter(cand_by_id[a["fields"]["Candidate"][0]]["Source"] for a in hired)
n = len(hired)
for s, c in src.most_common():
    print(f"  {s}: {c}/{n} = {100*c/n:.1f}%")

# ---- Claim 1: per-source efficiency ----
sec("Channel efficiency (apps, screened, offered, hired, hire rate/app, offer/screen)")
for s in ["Job Board", "Referral", "Agency", "LinkedIn", "Career Site", "Campus"]:
    ids = {c["id"] for c in cands if c["fields"]["Source"] == s}
    a = [x for x in apps if x["fields"]["Candidate"][0] in ids]
    scr = [x for x in a if x["fields"].get("Screened On")]
    off = [x for x in scr if x["fields"].get("Offered On")]
    h = [x for x in a if x["fields"].get("Stage") == "Hired"]
    print(f"  {s:12s} apps={len(a):3d} scr={len(scr):3d} off={len(off):2d} hired={len(h):2d} "
          f"| hire/app={100*len(h)/len(a):.1f}% offer/scr={100*len(off)/max(len(scr),1):.1f}%")

# ---- Withdrawals & no-shows by source ----
sec("Withdrawals by source")
wd = [a for a in apps if a["fields"]["Stage"] == "Withdrawn"]
print(Counter(cand_by_id[a["fields"]["Candidate"][0]]["Source"] for a in wd))

# ---- Claim 2: offer acceptance ----
sec("CLAIM 2: offer acceptance")
st = Counter(o["fields"]["Status"] for o in offers)
dec_n = st["Accepted"] + st["Declined"]
print(f"  All offers: {st['Accepted']}/{len(offers)} = {100*st['Accepted']/len(offers):.1f}%")
print(f"  Decided-only: {st['Accepted']}/{dec_n} = {100*st['Accepted']/dec_n:.1f}%")
print(f"  Decline reasons: {Counter(o['fields'].get('Decline Reason') for o in offers if o['fields']['Status']=='Declined')}")
print("  Pending offer ages:",
      sorted((TODAY - d(o['fields']['Offered On'])).days
             for o in offers if o['fields']['Status'] == 'Pending'), "days")

# ---- Decision speed ----
sec("Offer decision speed (days, Offered On -> Decision On)")
acc = [(d(o["fields"]["Decision On"]) - d(o["fields"]["Offered On"])).days
       for o in offers if o["fields"]["Status"] == "Accepted" and o["fields"].get("Decision On")]
dec = [(d(o["fields"]["Decision On"]) - d(o["fields"]["Offered On"])).days
       for o in offers if o["fields"]["Status"] == "Declined" and o["fields"].get("Decision On")]
print(f"  Accepted: n={len(acc)} median={sorted(acc)[len(acc)//2]} max={max(acc)}")
print(f"  Declined: n={len(dec)} median={sorted(dec)[len(dec)//2]}")

# ---- Funnel ----
sec("Funnel")
n = len(apps)
scr = sum(1 for a in apps if a["fields"].get("Screened On"))
i1 = sum(1 for a in apps if a["fields"].get("First Interview On"))
fin = sum(1 for a in apps if a["fields"].get("Final Interview On"))
off = sum(1 for a in apps if a["fields"].get("Offered On"))
h = sum(1 for a in apps if a["fields"].get("Stage") == "Hired")
print(f"  Applied {n} -> Screened {scr} ({100*scr/n:.0f}%) -> Interview {i1} ({100*i1/n:.0f}%) "
      f"-> Final {fin} ({100*fin/n:.0f}%) -> Offer {off} ({100*off/n:.1f}%) -> Hired {h} ({100*h/n:.1f}%)")

# ---- Timing ----
def med(xs):
    xs = sorted(xs); return xs[len(xs)//2] if xs else None
ap2sc = [(d(a["fields"]["Screened On"]) - d(a["fields"]["Applied On"])).days
         for a in apps if a["fields"].get("Screened On")]
sc2off = [(d(a["fields"]["Offered On"]) - d(a["fields"]["Screened On"])).days
          for a in apps if a["fields"].get("Offered On")]
print(f"  Applied->Screened median {med(ap2sc)}d; Screened->Offered median {med(sc2off)}d")

# ---- Zombie pipeline ----
sec("Pipeline hygiene")
active = [a for a in apps if a["fields"]["Status"] == "Active"]
ages = [(TODAY - d(a["fields"]["Applied On"])).days for a in active]
zomb = Counter(job_by_id[a["fields"]["Opening"][0]]["Status"] for a in active)
print(f"  Active apps: {len(active)}; >100d: {sum(1 for x in ages if x>100)}; median age {med(ages)}d")
print(f"  Active by job status: {dict(zomb)}")
print("  Open reqs past Target Close:",
      sum(1 for j in jobs if j["fields"]["Status"]=="Open" and j["fields"].get("Target Close")
          and d(j["fields"]["Target Close"]) < TODAY), "/", sum(1 for j in jobs if j["fields"]["Status"]=="Open"))

# ---- Stale offers detail ----
sec("Stale pending offers")
for o in offers:
    f = o["fields"]
    if f["Status"] == "Pending":
        dec_ok = f.get("Decision On") and d(f["Decision On"]) < TODAY
        print(f"  {f['Offer ID']}: offered {f['Offered On']} age {(TODAY-d(f['Offered On'])).days}d "
              f"decision_on={f.get('Decision On')} {'STALE' if dec_ok else 'no decision date'}")

# ---- Duplicates ----
sec("Duplicate candidate names")
names = Counter(c["fields"]["Full Name"] for c in cands)
dups = {k: v for k, v in names.items() if v > 1}
print(f"  {len(dups)} names x2 -> {len(dups)*2} records of {len(cands)} = {100*len(dups)*2/len(cands):.1f}%")

# ---- Comp sanity ----
sec("Comp gap sanity")
rows = []
for o in offers:
    f = o["fields"]
    a = app_by_id[f["Application"][0]]
    c = cand_by_id[a["Candidate"][0]]
    rows.append((f["Offer ID"], f["Status"], c["Expected CTC"], f["Base CTC"]))
print("  Offers >50% above expected CTC:", sum(1 for r in rows if r[3] > r[2]*1.5), "/", len(rows))
acc_rows = [r for r in rows if r[1] == "Accepted"]
print("  Accepted offers with base < expected:", sum(1 for r in acc_rows if r[3] < r[2]), "/", len(acc_rows))
dec_rows = [r for r in rows if r[1] == "Declined"]
print("  Declined offers with base < expected:", sum(1 for r in dec_rows if r[3] < r[2]), "/", len(dec_rows))

# ---- Interviews ----
sec("Interviews")
oc = Counter(i["fields"]["Outcome"] for i in ivs)
print(" ", dict(oc))
done = [i for i in ivs if i["fields"]["Outcome"] == "Completed"]
print(f"  Completed {len(done)}; missing Recommendation {sum(1 for i in done if not i['fields'].get('Recommendation'))}")

# ---- Rejection reasons ----
sec("Rejection reasons x job status (Position Cancelled check)")
pc = [a for a in apps if a["fields"].get("Rejection Reason") == "Position Cancelled"]
print(" ", dict(Counter(job_by_id[a["fields"]["Opening"][0]]["Status"] for a in pc)))

print("\nAll checks complete.")
