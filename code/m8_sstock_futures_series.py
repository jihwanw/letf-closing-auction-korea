"""JFM revision (not part of the registered plan): daily series of the single-stock futures held by the funds, from the KRX Data Marketplace
(screen MDCSTAT12601, one request per contract; one login attempt, no retries). Contract identifiers are the ISINs in the exchange's own portfolio deposit files
(data/m7/krx_pdf_single.parquet, SECUGRP_ID == 'FU'). Output: data/m7/krx_sstock_fut_<isin>.parquet and results/m8_jfm/futures_series_raw_check.json"""
import os, json, configparser
import pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); BASE=os.path.join(HERE,"..","data","m7"); OUT=os.path.join(HERE,"..","results","m8_jfm"); os.makedirs(OUT,exist_ok=True)
d=pd.read_parquet(os.path.join(BASE,"krx_pdf_single.parquet")); f=d[d.SECUGRP_ID=="FU"]
isins=sorted(f.COMPST_ISU_CD.unique()); names=f.drop_duplicates("COMPST_ISU_CD").set_index("COMPST_ISU_CD").COMPST_ISU_NM.to_dict()
cfg=configparser.ConfigParser(); cfg.read("/Users/jihwanw/PhD/code/api_info/api_keys.ini")
os.environ["KRX_ID"]=cfg["krx"]["krx_id"]; os.environ["KRX_PW"]=cfg["krx"]["krx_pw"]
from pykrx.website.comm.auth import get_auth_session
s=get_auth_session(); assert s is not None,"KRX login failed"
url="https://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd"; chk={}
for i in isins:
    r=s.post(url,data={"bld":"dbms/MDC/STAT/standard/MDCSTAT12601","locale":"ko_KR","isuCd":i,"strtDd":"20260527","endDd":"20261125","csvxls_isNo":"false"})
    rows=r.json().get("output",[]); assert rows,(i,"no rows",r.text[:200])
    k=pd.DataFrame(rows); k["date"]=pd.to_datetime(k.TRD_DD,format="%Y/%m/%d")
    for c in [c for c in k.columns if c not in("TRD_DD","date","FLUC_TP_CD")]: k[c]=pd.to_numeric(k[c].astype(str).str.replace(",",""),errors="coerce")
    k=k.set_index("date").sort_index(); k.to_parquet(os.path.join(BASE,f"krx_sstock_fut_{i}.parquet"))
    chk[i]={"name":names[i],"n":int(len(k)),"first":str(k.index.min().date()),"last":str(k.index.max().date()),"columns":list(k.columns)}
    print(i,names[i],chk[i]["n"],chk[i]["first"],chk[i]["last"])
json.dump(chk,open(os.path.join(OUT,"futures_series_raw_check.json"),"w"),indent=1)
