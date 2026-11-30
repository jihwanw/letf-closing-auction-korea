"""Look up candidate references on Crossref and print the record fields needed for a bib entry.
Usage: venv python code/crossref_lookup.py  (edit CANDIDATES). Nothing is written; the author reads the output and
copies only records whose title/authors/venue match the intended paper into refs.bib."""
import requests, json, sys, time
H = {"User-Agent": "ref-check (mailto:jihwan.woo@gmail.com)"}
CANDIDATES = [
 "Barberis Shleifer Wurgler 2005 Comovement Journal of Financial Economics",
 "Greenwood Thesmar 2011 Stock price fragility Journal of Financial Economics",
 "Anton Polk 2014 Connected stocks Journal of Finance",
 "Da Shive 2018 Exchange traded funds and asset return correlations European Financial Management",
 "Pagano Schwartz 2003 A closing call's impact on market quality at Euronext Paris Journal of Financial Economics",
 "Kandel Rindi Bosetti 2012 The effect of a closing call auction on market quality and trading strategies Journal of Financial Intermediation",
 "Comerton-Forde Lau McInish 2007 Opening and closing behavior following the introduction of call auctions in Singapore Pacific-Basin Finance Journal",
 "Harvey Liu Zhu 2016 and the cross-section of expected returns Review of Financial Studies",
 "Ferman Pinto 2019 Inference in differences-in-differences with few treated groups and heteroskedasticity Review of Economics and Statistics",
 "MacKinnon Webb 2020 Randomization inference for difference-in-differences with few treated clusters Journal of Econometrics",
 "Chordia Swaminathan 2000 Trading volume and cross-autocorrelations in stock returns Journal of Finance",
 "Hou 2007 Industry information diffusion and the lead-lag effect in stock returns Review of Financial Studies",
 "Lou Polk Skouras 2019 A tug of war: Overnight versus intraday expected returns Journal of Financial Economics",
 "Shleifer 1986 Do demand curves for stocks slope down Journal of Finance",
 "Harris Gurel 1986 Price and volume effects associated with changes in the S&P 500 list Journal of Finance",
 "Wurgler Zhuravskaya 2002 Does arbitrage flatten demand curves for stocks Journal of Business",
 "Stoll Whaley 1990 The dynamics of stock index and stock index futures returns Journal of Financial and Quantitative Analysis",
 "Chan 1992 A further analysis of the lead-lag relationship between the cash market and stock index futures market Review of Financial Studies",
 "Shleifer Vishny 1997 The limits of arbitrage Journal of Finance",
 "Henderson Pearson 2011 The dark side of financial innovation: A case study of the pricing of a retail financial product Journal of Financial Economics",
 "Celerier Vallee 2017 Catering to investors through security design: Headline rate and complexity Quarterly Journal of Economics",
 "Barber Lee Liu Odean 2009 Just how much do individual investors lose by trading Review of Financial Studies",
 "Brunnermeier Pedersen 2009 Market liquidity and funding liquidity Review of Financial Studies",
 "Glosten Nallareddy Zou 2021 ETF activity and informational efficiency of underlying securities Management Science",
 "Israeli Lee Sridharan 2017 Is there a dark side to exchange traded funds? An information perspective Review of Accounting Studies",
 "Petajisto 2011 The index premium and its hidden cost for index funds Journal of Empirical Finance",
 "Brodeur Le Sangnier Zylberberg 2016 Star Wars: The empirics strike back American Economic Journal: Applied Economics",
 "Abadie Diamond Hainmueller 2015 Comparative politics and the synthetic control method American Journal of Political Science",
 "Berkman Koch Tuttle Zhang 2012 Paying attention: Overnight returns and the hidden cost of buying at the open Journal of Financial and Quantitative Analysis",
 "Boehmer Jones Zhang Zhang 2021 Tracking retail investor activity Journal of Finance",
 "Hendershott Menkveld 2014 Price pressures Journal of Financial Economics",
 "Leung Santoli 2012 Leveraged exchange-traded funds: admissible leverage and risk horizon Journal of Investment Strategies",
 "Trainor 2010 Do leveraged ETFs increase volatility Technology and Investment",
 "Ang Cheng 2005 Financial innovations and market efficiency: the case of single stock futures Journal of Applied Finance",
 "Bessembinder Seguin 1992 Futures-trading activity and stock price volatility Journal of Finance",
 "Chan Chung Fong 2002 The informational role of stock and option volume Review of Financial Studies",
]
for q in CANDIDATES:
    try:
        r = requests.get("https://api.crossref.org/works", params={"query.bibliographic": q, "rows": 3}, headers=H, timeout=60).json()
    except Exception as e:
        print("ERR", q, e); continue
    print("\n###", q)
    for it in r["message"]["items"][:3]:
        au = ", ".join(f"{a.get('family','')} {a.get('given','')}".strip() for a in it.get("author", []))
        yr = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
        print(f"  DOI {it.get('DOI')} | {'; '.join(it.get('title', []))[:110]} | {'; '.join(it.get('container-title', []))[:50]} | {yr} vol {it.get('volume')} no {it.get('issue')} pp {it.get('page')} | {au[:120]}")
    time.sleep(0.3)
