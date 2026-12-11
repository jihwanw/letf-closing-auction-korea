"""JFM revision check: (i) valuation of the futures leg and (ii) contract rolls, from the exchange's daily portfolio deposit files (data/m7/krx_pdf_single.parquet).
(i) implied futures price per contract = valuation amount / (contracts per creation unit x 10) [multiplier of ten: prospectus fact card]; compared with the underlying's
close of the previous trading day (the file dated t is valued at the close of t-1, as in the manuscript). (ii) number of distinct futures contracts in a fund's file per day;
days on which the contract set changes; days with two or more contracts. Output: results/m8_jfm/futures_leg_checks.json"""
import os, json, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,"..","data","m7"); OUT=os.path.join(HERE,"..","results","m8_jfm"); os.makedirs(OUT,exist_ok=True)
pdf=pd.read_parquet(os.path.join(D,"krx_pdf_single.parquet")); pdf["date"]=pd.to_datetime(pdf["date"])
fut=pdf[pdf.SECUGRP_ID=="FU"].copy()
cl={}
for c in ("005930","000660"):
    d=pd.read_parquet(os.path.join(D,f"daily_{c}.parquet")); d.index=pd.to_datetime(d.index).tz_localize(None).normalize(); cl[c]=d["Close"]
fut["und"]=np.where(fut.COMPST_ISU_NM.str.startswith("SK하이닉스"),"000660",np.where(fut.COMPST_ISU_NM.str.startswith("삼성전자"),"005930",None))
assert fut.und.notna().all(), fut[fut.und.isna()].COMPST_ISU_NM.unique()
fut["px_implied"]=fut.valu_amt/(fut.shares_per_CU*10)
days=sorted(pdf.date.unique()); prev={days[i]:days[i-1] for i in range(1,len(days))}
def prevclose(r):
    p=prev.get(r.date); s=cl[r.und]; return s.get(p) if p is not None else np.nan
fut["close_prev"]=fut.apply(prevclose,axis=1); fut["ratio"]=fut.px_implied/fut.close_prev
g=fut.dropna(subset=["ratio"]); lr=np.log(g.ratio)
res={"n_fund_day_contract_rows":int(len(g)),"ratio_implied_futures_price_to_prev_stock_close":{"median":float(g.ratio.median()),"p05":float(g.ratio.quantile(.05)),"p95":float(g.ratio.quantile(.95)),"min":float(g.ratio.min()),"max":float(g.ratio.max()),"abs_log_p95":float(lr.abs().quantile(.95))}}
# contracts per fund-day and rolls
n=fut.groupby(["code","date"]).COMPST_ISU_CD.nunique(); res["fund_days_with_futures"]=int(len(n)); res["fund_days_with_two_or_more_contracts"]=int((n>=2).sum()); res["max_contracts_in_one_file"]=int(n.max())
sets=fut.groupby(["code","date"]).COMPST_ISU_CD.apply(lambda x:frozenset(x)).unstack(0)
chg={}; 
for c in sets.columns:
    s=sets[c].dropna(); chg[c]=[str(d.date()) for d,(a,b) in zip(s.index[1:],zip(s.values[:-1],s.values[1:])) if a!=b]
res["contract_set_change_dates_by_fund"]=chg; res["distinct_change_dates"]=sorted(set(x for v in chg.values() for x in v))
two=n[n>=2].reset_index(); res["two_contract_dates"]=sorted(set(str(d.date()) for d in two.date))
json.dump(res,open(os.path.join(OUT,"futures_leg_checks.json"),"w"),indent=1); print(json.dumps({k:v for k,v in res.items() if k!="contract_set_change_dates_by_fund"},indent=1))

# (iii) complex-level leg slopes excluding adjustment days whose file or next-day file has two contracts or a change of the contract set
import sys; sys.path.insert(0,HERE)
import m7v4_letf_analysis as m, m7v4_stage2_analysis as st2
roll_files=set(pd.Timestamp(x) for x in res["two_contract_dates"])|set(pd.Timestamp(x) for x in res["distinct_change_dates"])
nxt={days[i]:days[i+1] for i in range(len(days)-1)}
C={}
for und in ["005930","000660"]:
    funds=st2.STOCK_FUNDS[und]+st2.FUT_FUNDS[und]
    legs={c:pd.read_parquet(os.path.join(m.OUT,f"pdf_legs_{c}.parquet")) for c in funds}
    idx=sorted(set.union(*[set(d.index) for d in legs.values()])); tot=pd.DataFrame(index=pd.DatetimeIndex(idx))
    for col in ["stock_leg_trade_krw","fut_leg_trade_krw","model_demand_krw"]: tot[col]=sum(legs[c][col].reindex(tot.index) for c in funds)
    tot=tot.dropna(); keep=[d for d in tot.index if (d not in roll_files) and (nxt.get(d) not in roll_files)]
    sub=tot.loc[keep]; out={}
    for lab,t in (("all_days",tot),("excluding_roll_days",sub)):
        bs,_,sn=m.ols_full(t.stock_leg_trade_krw.values,t[["model_demand_krw"]].values); bf,_,fn=m.ols_full(t.fut_leg_trade_krw.values,t[["model_demand_krw"]].values)
        out[lab]={"n_days":int(len(t)),"stock_slope":float(bs[0]),"stock_se_nw":float(sn[0]),"fut_slope":float(bf[0]),"fut_se_nw":float(fn[0])}
    C[und]=out
res["complex_slopes_excluding_roll_days"]=C
json.dump(res,open(os.path.join(OUT,"futures_leg_checks.json"),"w"),indent=1); print(json.dumps(C,indent=1))

# (iv) stock-leg valuation check: implied price of the stock row (valuation amount / shares per creation unit) against the previous trading day's close
st=pdf[pdf.SECUGRP_ID=="ST"].copy()
st["und"]=np.where(st.COMPST_ISU_CD=="000660","000660",np.where(st.COMPST_ISU_CD=="005930","005930",None)); st=st[st.und.notna() & (st.shares_per_CU>0)]
st["px_implied"]=st.valu_amt/st.shares_per_CU
st["close_prev"]=st.apply(lambda r: cl[r.und].get(prev.get(r.date)) if prev.get(r.date) is not None else np.nan,axis=1)
sv=st.dropna(subset=["close_prev"]); rel=(sv.px_implied/sv.close_prev-1).abs()
res["stock_valuation_check"]={"n_rows":int(len(sv)),"n_equal_within_0p0005":int((rel<0.0005).sum()),"max_abs_rel_diff":float(rel.max()),"n_rows_not_equal":int((rel>=0.0005).sum())}
json.dump(res,open(os.path.join(OUT,"futures_leg_checks.json"),"w"),indent=1); print(res["stock_valuation_check"])
