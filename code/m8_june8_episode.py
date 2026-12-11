"""Introduction example (JFM revision): the closing price of the ACE SK hynix single-stock leveraged ETF (0194T0) on 2026-06-08 and the next day,
from the exchange's daily ETF series (krx_etf_daily_*.parquet) and the exchange's daily stock series (krx_stock_daily_000660.parquet).
Output: results/m8_jfm/june8_episode.json"""
import os, json, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,"..","data","m7"); OUT=os.path.join(HERE,"..","results","m8_jfm"); os.makedirs(OUT,exist_ok=True)
HY_LONG=["0194T0","0194R0","0198D0","0197W0","0193T0","0192L0","0195S0"]   # long single-stock funds on SK hynix (product table: seven; 0197X0 is the inverse fund)
d8,d9=pd.Timestamp("2026-06-08"),pd.Timestamp("2026-06-09")
etf={}
for c in HY_LONG+["0197X0"]:
    x=pd.read_parquet(os.path.join(D,f"krx_etf_daily_{c}.parquet")); x.index=pd.to_datetime(x.index).normalize(); etf[c]=x
st=pd.read_parquet(os.path.join(D,"krx_stock_daily_000660.parquet")); prev=st.TDD_CLSPRC.shift(1)
def r(x,d): 
    i=x.index.get_loc(d); return float(x.TDD_CLSPRC.iloc[i]/x.TDD_CLSPRC.iloc[i-1]-1)
a=etf["0194T0"]
res={"date_shock":"2026-06-08","trading_days_after_launch":int(len(a.loc["2026-05-27":"2026-06-08"])-1),
 "ace_close_krw":float(a.loc[d8,"TDD_CLSPRC"]),"ace_ret_d8":r(a,d8),"ace_close_over_nav_d8":float(a.loc[d8,"TDD_CLSPRC"]/a.loc[d8,"LST_NAV"]-1),"ace_nav_ret_d8":float(a.loc[d8,"LST_NAV"]/a.shift(1).loc[d8,"LST_NAV"]-1),
 "stock_ret_d8":float(st.loc[d8,"TDD_CLSPRC"]/prev.loc[d8]-1),"stock_ret_d9":float(st.loc[d9,"TDD_CLSPRC"]/prev.loc[d9]-1),
 "ace_ret_d9":r(a,d9),"ace_close_over_nav_d9":float(a.loc[d9,"TDD_CLSPRC"]/a.loc[d9,"LST_NAV"]-1)}
oth=[c for c in HY_LONG if c!="0194T0"]
res["others_ret_d8_min"]=min(r(etf[c],d8) for c in oth); res["others_ret_d8_max"]=max(r(etf[c],d8) for c in oth)
res["others_ret_d9_min"]=min(r(etf[c],d9) for c in oth); res["others_ret_d9_max"]=max(r(etf[c],d9) for c in oth)
res["others_max_abs_close_over_nav_d8"]=max(abs(float(etf[c].loc[d8,"TDD_CLSPRC"]/etf[c].loc[d8,"LST_NAV"]-1)) for c in oth)
res["n_other_long_funds"]=len(oth)
json.dump(res,open(os.path.join(OUT,"june8_episode.json"),"w"),indent=1); print(json.dumps(res,indent=1))
