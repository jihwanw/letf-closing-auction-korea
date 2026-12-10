"""JFM revision check: re-run the registered stage-1 analysis with SK hynix's close on 2026-06-24 replaced by the exchange's value
(KRX 2,580,000 vs Yahoo 2,621,000; the only one of 248 treated-stock opens/closes that differs). Same seed, same code (imported unchanged).
Output: results/m8_jfm/krx_close_sensitivity.json (headline cells, original vs corrected)."""
import os, sys, json, io, contextlib
import pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import m7v4_letf_analysis as m
OUT=os.path.join(HERE,"..","results","m8_jfm"); os.makedirs(OUT,exist_ok=True)
k=pd.read_parquet(os.path.join(HERE,"..","data","m7","krx_stock_daily_000660.parquet"))
orig=m.load_daily
def patched(code):
    d=orig(code).copy()
    if code=="000660":
        for dt in k.index:
            if dt in d.index and d.at[dt,"Close"]!=k.at[dt,"TDD_CLSPRC"]: d.at[dt,"Close"]=float(k.at[dt,"TDD_CLSPRC"]); print("patched",code,dt.date(),flush=True)
    return d
m.load_daily=patched; m.OUT=OUT
with contextlib.redirect_stdout(io.StringIO()) as buf: m.main()
print("\n".join(l for l in buf.getvalue().splitlines() if l.startswith("patched")))
new=json.load(open(os.path.join(OUT,"summary.json"))); old=json.load(open(os.path.join(HERE,"..","results","m7v4_letf","summary.json")))
res={}
for name in m.TREATED:
    for key in ["r_on|mkt|nodummy|full","r_on|mkt_us|nodummy|full"]:
        o,n=old["H1"][name]["cells"][key],new["H1"][name]["cells"][key]
        res[f"{name}|{key}"]={"orig":{"b_pre":o["pre"]["b"],"b_post":o["post"]["b"],"z_hc":o["did_z_hc"],"z_nw":o["did_z_nw"]},"krx_close":{"b_pre":n["pre"]["b"],"b_post":n["post"]["b"],"z_hc":n["did_z_hc"],"z_nw":n["did_z_nw"]}}
for k2 in old["placebo"]:
    if not k2.startswith("pairs") and k2 in new["placebo"]:
        res["placebo|"+k2]={"orig":{x:old["placebo"][k2].get(x) for x in("rank_hc_one_sided","rank_nw_one_sided")},"krx_close":{x:new["placebo"][k2].get(x) for x in("rank_hc_one_sided","rank_nw_one_sided")}}
os.remove(os.path.join(OUT,"summary.json"))
json.dump(res,open(os.path.join(OUT,"krx_close_sensitivity.json"),"w"),indent=1,default=float); print(json.dumps(res,indent=1,default=float))
