"""Donor-pool sensitivity without SK Square (402340), regenerated from stored per-pair z values (no re-estimation).
Replaces the unrecorded inline step that had produced stage2.json donor_pool.sensitivity_excluding_402340 on 2026-11-29.
Usage: m8_donor_sensitivity.py [--write]   (default: print and compare with the stored key; --write adds the key to stage2.json)"""
import json, os, sys, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(HERE,"..","results","m7v4_letf")
s1=json.load(open(os.path.join(R,"summary.json"))); s2=json.load(open(os.path.join(R,"stage2.json"))); DP=s2["donor_pool"]
out={"note":"SK Square (402340, SK hynix's parent holding company) removed from the donor pool; ordered pairs among the remaining 10 donors; computed from the stored per-pair z values (no re-estimation)"}
for ctl in ("mkt","mkt_us"):
    pairs=[p for p in DP[f"pairs|{ctl}"] if "402340" not in p["pair"]]
    cell=s1["H1"]["hy_to_ss"]["cells"][f"r_on|{ctl}|nodummy|full"]
    zh=np.array([p["z_hc"] for p in pairs]); zn=np.array([p["z_nw"] for p in pairs])
    out[f"hy_to_ss|{ctl}"]={"n_pairs":len(pairs),"rank_hc_one_sided":int(1+(zh<=cell["did_z_hc"]).sum()),"rank_nw_one_sided":int(1+(zn<=cell["did_z_nw"]).sum()),
                            "placebo_z_hc_mean":float(zh.mean()),"placebo_z_hc_sd":float(zh.std(ddof=1))}
print(json.dumps(out,indent=1))
old=DP.get("sensitivity_excluding_402340")
if old:
    for k in ("hy_to_ss|mkt","hy_to_ss|mkt_us"):
        print(k,"stored:",{x:old[k][x] for x in("n_pairs","rank_hc_one_sided","rank_nw_one_sided")})
if "--write" in sys.argv:
    DP["sensitivity_excluding_402340"]=out; json.dump(s2,open(os.path.join(R,"stage2.json"),"w"),indent=1)

# ---- group-affiliate variants (JFM revision): the same sensitivity for the Samsung affiliates in the pool and for all three group affiliates
AFF = {"samsung_affiliates_028260_009150": {"028260", "009150"}, "all_group_affiliates_402340_028260_009150": {"402340", "028260", "009150"}}
res = {}
for lab, drop in AFF.items():
    res[lab] = {"dropped": sorted(drop)}
    for ctl in ("mkt", "mkt_us"):
        pairs = [p for p in DP[f"pairs|{ctl}"] if not (set(p["pair"].split("->")) & drop)]
        cell = s1["H1"]["hy_to_ss"]["cells"][f"r_on|{ctl}|nodummy|full"]
        zh = np.array([p["z_hc"] for p in pairs]); zn = np.array([p["z_nw"] for p in pairs])
        res[lab][f"hy_to_ss|{ctl}"] = {"n_pairs": len(pairs), "rank_hc_one_sided": int(1 + (zh <= cell["did_z_hc"]).sum()), "rank_nw_one_sided": int(1 + (zn <= cell["did_z_nw"]).sum())}
os.makedirs(os.path.join(HERE, "..", "results", "m8_jfm"), exist_ok=True)
json.dump(res, open(os.path.join(HERE, "..", "results", "m8_jfm", "donor_affiliate_sensitivity.json"), "w"), indent=1); print(json.dumps(res, indent=1))
