"""JFM revision (not part of the registered plan): how large the funds' futures leg is relative to the single-stock futures market.
Inputs: exchange portfolio deposit files (krx_pdf_single), fund listed shares (krx_etf_daily_*), contract daily series (m8_sstock_futures_series.py), stock closes (krx_stock_daily_*).
Timing as in the manuscript: the file dated t is valued at the close of t-1 (position held after the close-(t-1) rebalancing); the trade of day t is file(t+1) - file(t) at the CU count outstanding at the start of day t.
Quantities per underlying and day: (a) funds' contracts held at the close of t-1 over the contract's open interest at t-1; (b) funds' net and gross trade in contracts on day t over the contract's volume on day t;
(c) basis proxy: futures close (15:45 session end) over the stock's closing price of the same day, for the contract with the largest fund position. Output: results/m8_jfm/futures_market_depth.json"""
import os, json, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,"..","data","m7"); OUT=os.path.join(HERE,"..","results","m8_jfm")
CU={"0193L0":20000,"0198B0":5000,"0198D0":5000}
p=pd.read_parquet(os.path.join(D,"krx_pdf_single.parquet")); p["date"]=pd.to_datetime(p["date"])
fu=p[p.SECUGRP_ID=="FU"].copy()
fu["und"]=np.where(fu.COMPST_ISU_NM.str.startswith("SK하이닉스"),"000660",np.where(fu.COMPST_ISU_NM.str.startswith("삼성전자"),"005930",None)); assert fu.und.notna().all()
ncu={}
for code in fu.code.unique():
    s=pd.read_parquet(os.path.join(D,f"krx_etf_daily_{code}.parquet")); s.index=pd.to_datetime(s.index).tz_localize(None); ncu[code]=(s["LIST_SHRS"]/CU.get(code,25000))
fu["ncu_start"]=[ncu[c].shift(1).get(d,np.nan) for c,d in zip(fu.code,fu.date)]
fu["pos"]=fu.shares_per_CU*fu.ncu_start       # contracts held at the close of t-1
ser={i:pd.read_parquet(os.path.join(D,f"krx_sstock_fut_{i}.parquet")) for i in fu.COMPST_ISU_CD.unique()}
days=sorted(p.date.unique()); nxt={days[i]:days[i+1] for i in range(len(days)-1)}; prv={days[i]:days[i-1] for i in range(1,len(days))}
stk={c:pd.read_parquet(os.path.join(D,f"krx_stock_daily_{c}.parquet")) for c in ("005930","000660")}
res={}
for und in ("000660","005930"):
    f=fu[fu.und==und]; pos=f.groupby(["date","COMPST_ISU_CD"]).pos.sum().unstack(fill_value=0.0)
    # (a) holdings over open interest at t-1
    a=[]
    for d,row in pos.iterrows():
        pd_=prv.get(d)
        if pd_ is None: continue
        for i,v in row.items():
            if v<=0 or pd.Timestamp(pd_) not in ser[i].index: continue
            oi=ser[i].loc[pd_,"ACC_OPNINT_QTY"]
            if oi>0: a.append(dict(date=d,isin=i,pos=v,oi=oi,share=v/oi))
    a=pd.DataFrame(a)
    # (b) trade on day t over volume on day t, with fund-level differences at unchanged CU count
    fl=f.set_index(["code","date","COMPST_ISU_CD"]).shares_per_CU.unstack(fill_value=0.0)
    b=[]
    for d in days:
        if d not in nxt: continue
        n=nxt[d]; net={}; gross={}
        for code in f.code.unique():
            if (code,d) not in fl.index or (code,n) not in fl.index:
                continue
            for i in fl.columns:
                dlt=(fl.loc[(code,n),i]-fl.loc[(code,d),i])*ncu[code].shift(1).get(d,np.nan)
                if dlt!=0 and np.isfinite(dlt):
                    net[i]=net.get(i,0)+dlt; gross[i]=gross.get(i,0)+abs(dlt)
        for i in net:
            if pd.Timestamp(d) in ser[i].index and ser[i].loc[d,"ACC_TRDVOL"]>0:
                b.append(dict(date=d,isin=i,net=abs(net[i]),gross=gross[i],vol=ser[i].loc[d,"ACC_TRDVOL"]))
    b=pd.DataFrame(b)
    # (c) basis proxy on the contract with the largest fund position at the close of t-1 -> day t close
    c=[]
    for d,row in pos.iterrows():
        i=row.idxmax()
        if row.max()<=0 or pd.Timestamp(d) not in ser[i].index or pd.Timestamp(d) not in stk[und].index: continue
        c.append(dict(date=d,isn=i,fut_close=ser[i].loc[d,"TDD_CLSPRC"],spot=ser[i].loc[d,"SPOT_PRC"],stock_close=stk[und].loc[d,"TDD_CLSPRC"]))
    c=pd.DataFrame(c); c["basis"]=c.fut_close/c.stock_close-1; c["spot_vs_close"]=c.spot/c.stock_close-1
    q=lambda s:{"n":int(len(s)),"median":float(s.median()),"p05":float(s.quantile(.05)),"p95":float(s.quantile(.95)),"max":float(s.max())}
    res[und]={"funds_position_over_open_interest":q(a.share) if len(a) else None,
              "net_trade_over_volume":q(b.net/b.vol) if len(b) else None,"gross_trade_over_volume":q(b.gross/b.vol) if len(b) else None,
              "futures_close_over_stock_close_minus_1":q(c.basis),"abs_basis":q(c.basis.abs()),
              "spot_field_over_stock_close_minus_1":q(c.spot_vs_close),"spot_field_equals_stock_close_share":float((c.spot_vs_close.abs()<1e-9).mean()),
              "median_daily_volume_contracts_funds_contract":float(c.apply(lambda r:ser[r.isn].loc[r.date,"ACC_TRDVOL"],axis=1).median()),
              "n_days":int(len(c))}

# second path (SK hynix and Samsung): contracts x CU count x 10 x spot field at the previous close, over the files' valuation amount (should be about 1)
ratios={}
for und in ("000660","005930"):
    f=fu[fu.und==und].copy(); v=(f.valu_amt*f.ncu_start).groupby(f.date).sum(); n={}
    for d,g in f.groupby("date"):
        pr=prv.get(d)
        if pr is None: continue
        s=0.0
        for rr in g.itertuples():
            if pd.Timestamp(pr) in ser[rr.COMPST_ISU_CD].index: s+=rr.shares_per_CU*rr.ncu_start*10*ser[rr.COMPST_ISU_CD].loc[pr,"SPOT_PRC"]
        n[d]=s
    q=(pd.Series(n)/v).dropna(); res[und]["valuation_cross_check_ratio"]={"n":int(len(q)),"median":float(q.median()),"min":float(q.min()),"max":float(q.max())}
json.dump(res,open(os.path.join(OUT,"futures_market_depth.json"),"w"),indent=1); print(json.dumps(res,indent=1))
