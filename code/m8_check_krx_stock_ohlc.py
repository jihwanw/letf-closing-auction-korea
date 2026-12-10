"""JFM revision check (not part of the registered plan): compare the Yahoo daily Open/Close of the two treated stocks
with the exchange's own daily series (KRX Data Marketplace MDCSTAT01701, authenticated session as in m7_krx_collect.py).
Output: results/m8_jfm/krx_stock_ohlc_check.json and data/m7/krx_stock_daily_<code>.parquet. One login attempt; no retries."""
import os, json, configparser
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); BASE=os.path.join(HERE,"..","data","m7"); OUT=os.path.join(HERE,"..","results","m8_jfm")
os.makedirs(OUT,exist_ok=True)
ISIN={"005930":"KR7005930003","000660":"KR7000660001"}
START,END="20260527","20261125"   # sample freeze date of the manuscript
cfg=configparser.ConfigParser(); cfg.read("/Users/jihwanw/PhD/code/api_info/api_keys.ini")
os.environ["KRX_ID"]=cfg["krx"]["krx_id"]; os.environ["KRX_PW"]=cfg["krx"]["krx_pw"]
from pykrx.website.comm.auth import get_auth_session
s=get_auth_session(); assert s is not None,"KRX login failed"
url="https://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd"
res={}
for code,isin in ISIN.items():
    r=s.post(url,data={"bld":"dbms/MDC/STAT/standard/MDCSTAT01701","locale":"ko_KR","isuCd":isin,"strtDd":START,"endDd":END,"adjStkPrc_check":"N","adjStkPrc":"2","share":"1","money":"1","csvxls_isNo":"false"})
    rows=r.json().get("output",[]); assert rows,(code,"no rows",r.text[:200])
    k=pd.DataFrame(rows); k["date"]=pd.to_datetime(k["TRD_DD"],format="%Y/%m/%d")
    for c in ["TDD_OPNPRC","TDD_CLSPRC","TDD_HGPRC","TDD_LWPRC","ACC_TRDVOL"]:
        k[c]=pd.to_numeric(k[c].astype(str).str.replace(",",""),errors="coerce")
    k=k.set_index("date").sort_index(); k.to_parquet(os.path.join(BASE,f"krx_stock_daily_{code}.parquet"))
    y=pd.read_parquet(os.path.join(BASE,f"daily_{code}.parquet")); y.index=pd.to_datetime(y.index).tz_localize(None).normalize()
    j=k.join(y[["Open","Close"]],how="inner")
    do=(j["TDD_OPNPRC"]-j["Open"]).abs(); dc=(j["TDD_CLSPRC"]-j["Close"]).abs()
    # overnight return from each source
    ov_k=np.log(k["TDD_OPNPRC"]/k["TDD_CLSPRC"].shift(1)); ov_y=np.log(y["Open"]/y["Close"].shift(1))
    ov=pd.concat([ov_k,ov_y],axis=1,keys=["k","y"]).dropna().loc[k.index.min():]
    res[code]={"n_krx_days":int(len(k)),"n_matched_days":int(len(j)),"open_exact_match":int((do==0).sum()),"close_exact_match":int((dc==0).sum()),
      "open_max_abs_diff_krw":float(do.max()),"close_max_abs_diff_krw":float(dc.max()),
      "overnight_logret_max_abs_diff":float((ov["k"]-ov["y"]).abs().max()),"overnight_corr":float(ov["k"].corr(ov["y"])),"n_overnight":int(len(ov))}
json.dump(res,open(os.path.join(OUT,"krx_stock_ohlc_check.json"),"w"),indent=1); print(json.dumps(res,indent=1))
