"""Collect product-level descriptive facts for the Korean single-stock leveraged/inverse ETFs (D4, approved 2026-11-24).

Step 1 (this script): Naver Finance ETF API (secondary source that relays KRX/asset-manager fields) ->
  data/m7/etf_product_info_naver_<date>.json  and  docs/PRODUCT_TABLE_draft_<date>.md (source_type: secondary).
Step 2 (separate): download each fund's 투자설명서/집합투자규약 (primary) from the asset manager or KOFIA and
  confirm replication method, hedge instrument, reference price time, rebalancing convention; upgrade rows to primary.
Nothing in the draft table is to be quoted in a manuscript until the primary document is on file.
"""
import json, re, datetime, pathlib, time
import pandas as pd, requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
TODAY = datetime.date.today().isoformat()
H = {"User-Agent": "Mozilla/5.0"}

def universe():
    u = pd.read_csv(sorted((ROOT / "data" / "m7").glob("universe_*.csv"))[-1], dtype=str)
    s = u[u["itemname"].str.contains("단일종목", na=False)].copy()
    s["marketSum"] = pd.to_numeric(s["marketSum"], errors="coerce")
    return s.sort_values("marketSum", ascending=False)[["itemcode", "itemname", "marketSum", "nav"]]

def naver(code):
    out = {"code": code}
    r = requests.get(f"https://m.stock.naver.com/api/stock/{code}/integration", headers=H, timeout=20); r.raise_for_status()
    d = r.json()
    for item in d.get("totalInfos", []):
        if item.get("key") in ("기초지수", "운용사", "펀드보수", "상장일", "순자산", "시가총액", "거래량", "52주 최고", "52주 최저", "펀드유형", "분류"):
            out[item["key"]] = item.get("value")
    for ic in d.get("iconInfos", []):
        out["icon_" + ic.get("code", "")] = ic.get("value")
    time.sleep(0.5)
    r2 = requests.get(f"https://m.stock.naver.com/api/etf/{code}/basic", headers=H, timeout=20)
    if r2.ok:
        b = r2.json(); out["etfSummary"] = b.get("etfSummary"); out["stockName"] = b.get("stockName")
        for k in ("etfBaseIdx", "listedDate", "companyName", "etfCategory", "totalExpenseRatio", "etfIndexInfo"):
            if k in b: out[k] = b[k]
    time.sleep(0.5)
    return out

def classify(row):
    """Replication-type hint from the official benchmark index name only (to be confirmed against the prospectus)."""
    idx = (row.get("기초지수") or row.get("etfBaseIdx") or "")
    name = row.get("stockName") or row.get("itemname") or ""
    hint = "futures-based index" if "선물" in idx or "선물" in name else "stock-based index"
    direction = "inverse -2x" if ("인버스" in name) else "leveraged +2x"
    return hint, direction

def main():
    uni = universe(); rows = []
    for _, u in uni.iterrows():
        try:
            r = naver(u["itemcode"])
        except Exception as e:
            r = {"code": u["itemcode"], "error": str(e)[:200]}
        r["itemname"] = u["itemname"]; r["marketSum_naver_100mKRW"] = None if pd.isna(u["marketSum"]) else float(u["marketSum"])
        r["replication_hint"], r["direction"] = classify(r)
        r["source"] = {"type": "secondary", "api": [f"https://m.stock.naver.com/api/stock/{u['itemcode']}/integration", f"https://m.stock.naver.com/api/etf/{u['itemcode']}/basic"], "accessed": TODAY}
        rows.append(r); print(u["itemcode"], u["itemname"], "|", r.get("운용사"), "|", r.get("기초지수"), "|", r["replication_hint"])
    out = ROOT / "data" / "m7" / f"etf_product_info_naver_{TODAY.replace('-', '')}.json"
    out.write_text(json.dumps({"built": TODAY, "n": len(rows), "rows": rows}, ensure_ascii=False, indent=1))
    # draft table
    L = [f"# 단일종목 레버리지·인버스 ETF 제품표 — 초안 (출처: Naver ETF API, 2차 자료; {TODAY})\n",
         "모든 행은 `source_type: secondary`. 복제 방식·헤지 수단·기준가 시점·리밸런싱 관행은 **투자설명서(1차 자료)로 확인한 뒤**에만 원고에 쓴다. '복제 힌트'는 기초지수 이름에 '선물'이 있는지로만 나눈 것이다.\n",
         "| 코드 | 상품명 | 운용사 | 기초지수 | 방향 | 복제 힌트(지수명 기준) | 보수 | 순자산(억원, Naver) | 투자설명서 |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['code']} | {r.get('stockName') or r['itemname']} | {r.get('운용사','')} | {r.get('기초지수') or r.get('etfBaseIdx','')} | {r['direction']} | {r['replication_hint']} | {r.get('펀드보수','')} | {r.get('marketSum_naver_100mKRW')} | [미수집] |")
    L.append("\n## 다음 단계 (1차 자료)\n- 운용사별 상품 페이지에서 투자설명서·집합투자규약 PDF 내려받기: 삼성자산운용(KODEX), 미래에셋(TIGER), 신한자산운용(SOL), 한화자산운용(PLUS), 한국투자신탁운용(ACE), KB자산운용(RISE), 하나자산운용(1Q), 키움투자자산운용(KIWOOM). 대안: 금융투자협회 전자공시(dis.kofia.or.kr).\n- 각 PDF에서 읽을 항목: 복제 방법(실물/합성, 스왑 상대), 레버리지 달성 수단(주식+선물, 선물만, 스왑), 기준가(NAV) 산정 시점과 리밸런싱 시점, 설정·환매 절차(T+? 결제), 유동성공급자, 상장일. 각 항목에 쪽 번호를 적는다.\n- 결과: `docs/INSTITUTIONAL_FACTS_letf_products.json` (카드 양식, source_type primary).")
    (ROOT / "paper" / "m7v2_qf" / f"PRODUCT_TABLE_draft_{TODAY.replace('-', '')}.md").write_text("\n".join(L))
    print("saved", out)

if __name__ == "__main__":
    main()
