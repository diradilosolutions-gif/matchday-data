"""Calibration test: does a calibration step make the model's percentages match what really happens?

TEST ONLY. Nothing here changes the site, the model or the picks. It writes two files the site does NOT read:
  data/calibration_report.md       - the before/after tables, in plain words
  data/calibration_candidate.json  - the fitted calibration, kept for later if we decide to switch it on

How it works
  1. The model in use (data/model_choice.json) predicts every past match, using only games played before it.
     These are the RAW probabilities and they are never changed.
  2. Matches older than the last HOLDOUT_DAYS are used to fit a small correction per market
     (calibrated p = sigmoid(a + b * logit(raw p)); for home/draw/away a matching 3-way version).
     Each market is fitted separately.
  3. The correction is then checked on the most recent HOLDOUT_DAYS of matches, which it never saw.
     Raw and calibrated are scored on the SAME holdout matches. A market only gets a correction if it
     beats the raw numbers there on BOTH log-loss (by at least MARGIN) and Brier score.

Usage:  python scripts/calibrate_test.py <folder with football-data.co.uk CSV files>
"""
import json, math, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import predict_v1, predict_v2, load_choice, describe, pmf  # noqa: E402
from backtest import load  # noqa: E402

D = Path(__file__).resolve().parent.parent / "data"
HOLDOUT_DAYS = int(__import__("os").environ.get("HOLDOUT_DAYS", 365))
MARGIN = 0.001          # a correction must cut the holdout log-loss by at least this much
ELIGIBLE = {"over15", "over25", "over35", "btts"}   # only goals markets can be switched on in this round;
# home/draw/away and Underdog +1.5 are tested and reported as diagnostics only (they were found well calibrated,
# and changing them would move the Underdogs with a case list)
MIN_HOLDOUT = 1000      # fewer holdout matches than this -> "inconclusive", nothing switched on
MIN_BAND = 100          # bands with at least this many holdout matches are checked band by band
BAND_SLACK = 2.0        # a checked band may not get worse than raw by more than this (percentage points)
L2 = 50.0               # pulls the fitted correction towards "no change" unless the data clearly disagree


# ------------------------------------------------------------------ calibration maps
def logit(p):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def sig(z):
    return 1 / (1 + math.exp(-z)) if z > -30 else 0.0


def fit_bin(ps, ys, l2=L2):
    """Newton fit of a, b in sigmoid(a + b*logit(p)), with b pulled towards 1 and a towards 0."""
    a, b = 0.0, 1.0
    for _ in range(60):
        ga = gb = haa = hab = hbb = 0.0
        for p, y in zip(ps, ys):
            x = logit(p); q = sig(a + b * x); e = q - y; w = max(q * (1 - q), 1e-9)
            ga += e; gb += e * x; haa += w; hab += w * x; hbb += w * x * x
        ga += l2 * a; haa += l2
        gb += l2 * (b - 1); hbb += l2
        det = haa * hbb - hab * hab
        if det <= 0:
            break
        da = (hbb * ga - hab * gb) / det; db = (haa * gb - hab * ga) / det
        a -= da; b -= db
        if abs(da) + abs(db) < 1e-10:
            break
    return [round(a, 5), round(b, 5)]


def ap_bin(p, ab):
    return sig(ab[0] + ab[1] * logit(p))


def ap_3(pr, P):
    b, c = P
    z = [b * math.log(max(x, 1e-9)) + c[i] for i, x in enumerate(pr)]
    m = max(z); e = [math.exp(v - m) for v in z]; s = sum(e)
    return [v / s for v in e]


def fit_3(rows, ks, l2=L2):
    """Gradient fit of 3-way scaling: p_i proportional to exp(b*log p_i + c_i)."""
    b, c, n = 1.0, [0.0, 0.0, 0.0], len(rows)
    for _ in range(400):
        gb, gc = 0.0, [0.0, 0.0, 0.0]
        for pr, k in zip(rows, ks):
            q = ap_3(pr, (b, c)); lp = [math.log(max(x, 1e-9)) for x in pr]
            gb += sum(q[i] * lp[i] for i in range(3)) - lp[k]
            for i in range(3):
                gc[i] += q[i] - (1 if i == k else 0)
        gb = (gb + l2 * (b - 1)) / n; gc = [(g + l2 * c[i]) / n for i, g in enumerate(gc)]
        b -= 0.5 * gb; c = [c[i] - 0.5 * gc[i] for i in range(3)]
        m = sum(c) / 3; c = [x - m for x in c]
    return [round(b, 5), [round(x, 5) for x in c]]


# ------------------------------------------------------------------ the markets
def over35(lam_h, lam_a, rho):
    A, B = pmf(lam_h, 10), pmf(lam_a, 10)
    tot = o = 0.0
    for i in range(11):
        for j in range(11):
            p = A[i] * B[j]
            if rho and i <= 1 and j <= 1:
                p *= (1 - lam_h * lam_a * rho if i == 0 and j == 0 else 1 + lam_h * rho if i == 0 and j == 1
                      else 1 + lam_a * rho if i == 1 and j == 0 else 1 - rho)
            tot += p
            if i + j >= 4:
                o += p
    return o / tot


MK = {  # market: (raw probability, did it happen?)
    "over15": (lambda r: r["over15"], lambda m, r: m["hg"] + m["ag"] >= 2),
    "over25": (lambda r: r["over25"], lambda m, r: m["hg"] + m["ag"] >= 3),
    "over35": (lambda r: r["over35"], lambda m, r: m["hg"] + m["ag"] >= 4),
    "btts":   (lambda r: r["btts"],   lambda m, r: m["hg"] > 0 and m["ag"] > 0),
    "dog15":  (lambda r: r["dog15"],  lambda m, r: ((m["hg"] - m["ag"]) if r["fav"] == "home" else (m["ag"] - m["hg"])) < 2),
}
NAMES = {"over15": "Over 1.5 goals", "over25": "Over 2.5 goals", "over35": "Over 3.5 goals",
         "btts": "Both teams score", "dog15": "Underdog +1.5"}
BANDS = {"fav": [(0, .5), (.5, .55), (.55, .6), (.6, .65), (.65, .75), (.75, 1.01)],
         "over15": [(0, .7), (.7, .8), (.8, .85), (.85, 1.01)], "over25": [(0, .4), (.4, .55), (.55, .7), (.7, 1.01)],
         "over35": [(0, .2), (.2, .3), (.3, .4), (.4, 1.01)], "btts": [(0, .45), (.45, .55), (.55, .65), (.65, 1.01)],
         "dog15": [(0, .7), (.7, .8), (.8, .85), (.85, 1.01)]}


def ll(p, y):
    return -math.log(max(1e-9, p if y else 1 - p))


def br(p, y):
    return (p - (1 if y else 0)) ** 2


def k3(m):
    return 0 if m["hg"] > m["ag"] else 1 if m["hg"] == m["ag"] else 2


def table(items, bands):
    """items: (said, happened) pairs -> markdown rows."""
    out = []
    for lo, hi in bands:
        g = [x for x in items if lo <= x[0] < hi]
        if not g:
            continue
        s = 100 * sum(x[0] for x in g) / len(g); h = 100 * sum(x[1] for x in g) / len(g)
        gap = h - s
        verdict = "✓ within chance" if abs(gap) <= max(3.0, 196 * math.sqrt(max(h / 100 * (1 - h / 100), .01) / len(g))) else ("⚠ too high" if gap < 0 else "⚠ too low")
        out.append(f"| {int(lo*100)}–{int(hi*100) if hi < 1 else 100}% | {len(g)} | {s:.0f}% | {h:.0f}% | {verdict} |")
    return out


def band_check(raw_items, cal_items, bands):
    """Bands are by the RAW probability, so raw and calibrated cover exactly the same matches.
    Returns (ok, notes): ok is False if any band with MIN_BAND+ matches is worse calibrated than raw."""
    ok, notes = True, []
    for lo, hi in bands:
        idx = [i for i, x in enumerate(raw_items) if lo <= x[0] < hi]
        if not idx:
            continue
        gr = abs(100 * sum(raw_items[i][1] - raw_items[i][0] for i in idx) / len(idx))
        gc = abs(100 * sum(cal_items[i][1] - cal_items[i][0] for i in idx) / len(idx))
        lab = f"{int(lo*100)}–{int(hi*100) if hi < 1 else 100}%"
        if len(idx) < MIN_BAND:
            notes.append(f"| {lab} | {len(idx)} | {gr:.1f} | {gc:.1f} | small sample: not judged |")
            continue
        worse = gc > gr + BAND_SLACK
        ok = ok and not worse
        notes.append(f"| {lab} | {len(idx)} | {gr:.1f} | {gc:.1f} | {'✗ worse' if worse else '✓ better' if gc < gr else '✓ no worse'} |")
    return ok, notes


def decide(ll_raw, ll_cal, b_raw, b_cal, bands_ok, n, market):
    if market not in ELIGIBLE:
        r = decide(ll_raw, ll_cal, b_raw, b_cal, bands_ok, n, "over15")
        return f"diagnostic only (would be: {r})"
    if n < MIN_HOLDOUT:
        return "inconclusive"
    if not (ll_raw - ll_cal >= MARGIN and b_cal < b_raw):
        return "reject"
    return "switch on" if bands_ok else "reject"


def main(folder):
    files = sorted(Path(folder).glob("*.csv"))
    groups = {}
    for f in files:
        groups.setdefault(f.stem.split("_")[0], []).append(str(f))
    if not groups:
        sys.exit(f"no CSV files found in {folder}")
    ch = load_choice(); desc = describe(ch); rho = ch.get("rho", 0.0) if ch.get("version") == 2 else 0.0
    print("model:", desc["name"])
    loaded = {lg: load(fl) for lg, fl in sorted(groups.items())}
    last = max((r[-1]["utc"] for r in loaded.values() if r), default="")
    cutoff = (datetime.strptime(last[:10], "%Y-%m-%d") - timedelta(days=HOLDOUT_DAYS)).strftime("%Y-%m-%d")
    print(f"fit on matches before {cutoff}; test on {cutoff} to {last[:10]}")
    recs = []
    for lg, rows in loaded.items():
        t0 = time.time()
        if len(rows) < 200:
            continue
        seen = {}
        for m in rows:
            nh, na = seen.get(m["home"], 0), seen.get(m["away"], 0)
            if ch.get("version") == 2:
                p = predict_v2(rows, m["home"], m["away"], m["utc"], ch["half_life"], ch["rho"], ch["prior"], ch["window_days"])
            else:
                p = predict_v1(rows, m["home"], m["away"], m["utc"])
            seen[m["home"]] = nh + 1; seen[m["away"]] = na + 1
            if not p:
                continue
            p["over35"] = over35(p["lam_h"], p["lam_a"], rho)
            recs.append((m, p, min(nh, na), lg))
        print(f"{lg}: {len(rows)} matches ({time.time() - t0:.0f}s)", flush=True)
    tr = [x for x in recs if x[0]["utc"][:10] < cutoff]
    te = [x for x in recs if x[0]["utc"][:10] >= cutoff]
    print(f"{len(tr)} fit matches, {len(te)} holdout matches")
    if len(te) < 50 or len(tr) < 100:
        sys.exit("not enough matches to run the test at all")

    cand = {"tested": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "model": desc["short"],
            "fit_matches": len(tr), "holdout_matches": len(te), "holdout_from": cutoff, "markets": {}}
    R = ["# Calibration test (test only: the site is not changed)", "",
         f"Model: {desc['name']}. Fitted on {len(tr)} matches before {cutoff}; tested on {len(te)} matches "
         f"from {cutoff} to {last[:10]} that the fit never saw.", "",
         "Log-loss and Brier score: lower is better for both. A market only gets a correction if, on the same "
         f"holdout matches, log-loss improves by at least {MARGIN} AND the Brier score also improves AND no "
         f"probability band with {MIN_BAND}+ matches gets more than {BAND_SLACK:.0f} points worse calibrated. Each market is "
         f"judged on its own. With fewer than {MIN_HOLDOUT} holdout matches the result is inconclusive and nothing is switched on.", ""]

    # 1X2
    pr = lambda p: [p["home"], p["draw"], p["away"]]
    fav = lambda q: (max(q[0], q[2]), 0 if q[0] >= q[2] else 2)
    P3 = fit_3([pr(p) for m, p, n, lg in tr], [k3(m) for m, p, n, lg in tr])
    raw = sum(-math.log(max(1e-9, pr(p)[k3(m)])) for m, p, n, lg in te) / len(te)
    cal = sum(-math.log(max(1e-9, ap_3(pr(p), P3)[k3(m)])) for m, p, n, lg in te) / len(te)
    b3 = lambda q, k: sum((q[j] - (j == k)) ** 2 for j in range(3))
    braw = sum(b3(pr(p), k3(m)) for m, p, n, lg in te) / len(te)
    bcal = sum(b3(ap_3(pr(p), P3), k3(m)) for m, p, n, lg in te) / len(te)
    ri = [(fav(pr(p))[0], k3(m) == fav(pr(p))[1]) for m, p, n, lg in te]
    ci = [(ap_3(pr(p), P3)[fav(pr(p))[1]], k3(m) == fav(pr(p))[1]) for m, p, n, lg in te]
    bok, bnotes = band_check(ri, ci, BANDS["fav"])
    dec = decide(raw, cal, braw, bcal, bok, len(te), "1x2"); use = dec == "switch on"
    cand["markets"]["1x2"] = {"decision": dec, "params": P3, "raw": round(raw, 4), "cal": round(cal, 4),
                              "brier_raw": round(braw, 4), "brier_cal": round(bcal, 4), "use": use}
    R += ["## Home / draw / away", "", f"Holdout log-loss: raw **{raw:.4f}** → calibrated **{cal:.4f}**; "
          f"Brier: raw **{braw:.4f}** → calibrated **{bcal:.4f}** "
          f"→ **{dec}**.", "",
          "Band check (same matches, grouped by the raw favourite chance; gap = |said − happened| in points):", "",
          "| Band | Games | Raw gap | Calibrated gap | Result |", "|---|---|---|---|---|"] + bnotes + ["",
          "Favourite win chance, holdout matches:", "", "**Raw (now)**", "", "| Favourite given | Games | Model said | Won | Verdict |", "|---|---|---|---|---|"]
    R += table([(fav(pr(p))[0], k3(m) == fav(pr(p))[1]) for m, p, n, lg in te], BANDS["fav"])
    R += ["", "**Calibrated** (same favourite as raw, its calibrated chance)", "", "| Favourite given | Games | Model said | Won | Verdict |", "|---|---|---|---|---|"]
    R += table(ci, BANDS["fav"])
    R += ["", "Raw favourite figures by how many games the teams had played (holdout):", "",
          "| Games played (fewer of the two) | Games | Model said | Won |", "|---|---|---|---|"]
    for lo, hi in ((0, 10), (10, 20), (20, 40), (40, 10**6)):
        g = [(fav(pr(p))[0], k3(m) == fav(pr(p))[1]) for m, p, n, lg in te if lo <= n < hi]
        if g:
            R.append(f"| {lo}–{hi - 1 if hi < 10**6 else '+'} | {len(g)} | {100*sum(x[0] for x in g)/len(g):.0f}% | {100*sum(x[1] for x in g)/len(g):.0f}% |")

    # binary markets
    for mk, (get, hit) in MK.items():
        ab = fit_bin([get(p) for m, p, n, lg in tr], [hit(m, p) for m, p, n, lg in tr])
        raw = sum(ll(get(p), hit(m, p)) for m, p, n, lg in te) / len(te)
        cal = sum(ll(ap_bin(get(p), ab), hit(m, p)) for m, p, n, lg in te) / len(te)
        braw = sum(br(get(p), hit(m, p)) for m, p, n, lg in te) / len(te)
        bcal = sum(br(ap_bin(get(p), ab), hit(m, p)) for m, p, n, lg in te) / len(te)
        ri = [(get(p), hit(m, p)) for m, p, n, lg in te]
        ci = [(ap_bin(get(p), ab), hit(m, p)) for m, p, n, lg in te]
        bok, bnotes = band_check(ri, ci, BANDS[mk])
        dec = decide(raw, cal, braw, bcal, bok, len(te), mk); use = dec == "switch on"
        cand["markets"][mk] = {"decision": dec, "params": ab, "raw": round(raw, 4), "cal": round(cal, 4),
                               "brier_raw": round(braw, 4), "brier_cal": round(bcal, 4), "use": use}
        R += ["", f"## {NAMES[mk]}", "", f"Holdout log-loss: raw **{raw:.4f}** → calibrated **{cal:.4f}**; "
              f"Brier: raw **{braw:.5f}** → calibrated **{bcal:.5f}** "
              f"→ **{dec}**.", "",
              "Band check (same matches, grouped by the raw chance; gap = |said − happened| in points):", "",
              "| Band | Games | Raw gap | Calibrated gap | Result |", "|---|---|---|---|---|"] + bnotes + ["",
              "| Model gave | Games | Raw said | Happened | Verdict |", "|---|---|---|---|---|"]
        R += table([(get(p), hit(m, p)) for m, p, n, lg in te], BANDS[mk])
        R += ["", "| Calibrated gave | Games | Said | Happened | Verdict |", "|---|---|---|---|---|"]
        R += table([(ap_bin(get(p), ab), hit(m, p)) for m, p, n, lg in te], BANDS[mk])

    on = [k for k, v in cand["markets"].items() if v["use"]]
    R += ["", "## Summary", "", "| Market | Log-loss raw | Log-loss cal | Brier raw | Brier cal | Decision |", "|---|---|---|---|---|---|"]
    for k, v in cand["markets"].items():
        R.append(f"| {NAMES.get(k, 'Home / draw / away')} | {v['raw']} | {v['cal']} | {v['brier_raw']} | {v['brier_cal']} | {v['decision']} |")
    R += ["", f"Markets that would get a correction: {', '.join(on) if on else 'none'}.",
          "Nothing is live: the site still shows the raw numbers until this is deliberately switched on."]
    (D / "calibration_candidate.json").write_text(json.dumps(cand, indent=1))
    (D / "calibration_report.md").write_text("\n".join(R) + "\n")
    print("\n".join(R[-12:]))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "hist")
