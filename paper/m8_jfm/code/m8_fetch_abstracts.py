"""Fetch the abstracts of the studies in the literature table from OpenAlex (by title) so that each 'Key finding' cell can be compared with the abstract.
Output: lit/refcheck_2026-12-10/abstracts.json (key -> title, doi, year, abstract). OpenAlex polite pool (mailto)."""
import re, json, time, urllib.request, urllib.parse, os
HERE=os.path.dirname(os.path.abspath(__file__)); PAPER=os.path.dirname(HERE)
bib=open(os.path.join(PAPER,'refs.bib'),encoding='utf-8').read()
KEYS="tuzun2013 avellanedazhang2010 charupatmiu2011 shum2016 bai2015 ivanovlenkey2018 bendavid2018 dashive2018 brown2021 glosten2021 israeli2017 paganoschwartz2003 bogousslavsky2023 jegadeeshwu2022 hillionsuominen2004 comertonforde2011 parksuenwan2022 bessembinder2016 hendershottmenkveld2014 zhao2026 lomackinlay1990 chordiaswaminathan2000 hou2007 barberis2005 antonpolk2014 hasbrouckseppi2001 pasquariellovega2015 stollwhaley1990 chan1992 bessembinderseguin1992 ahnkangryu2008 kangpark2008 ryuwebbyu2024 chengmadhavan2009".split()
out={}
for k in KEYS:
    m=re.search(r'@\w+\{'+k+r',(.*?)\n\}',bib,re.S); b=m.group(1)
    title=re.search(r'title\s*=\s*\{(.*?)\},?\n',b,re.S).group(1)
    t=re.sub(r'[{}\\]','',title).replace('\n',' ')
    url='https://api.openalex.org/works?'+urllib.parse.urlencode({'search':t,'per-page':3,'mailto':'jihwan.woo@gmail.com'})
    try:
        d=json.load(urllib.request.urlopen(url,timeout=30))['results']
    except Exception as e:
        out[k]={'error':str(e)}; continue
    best=None
    for w in d:
        wt=re.sub(r'[^a-z0-9 ]','',(w.get('title') or '').lower())
        if wt[:40]==re.sub(r'[^a-z0-9 ]','',t.lower())[:40]: best=w; break
    if not best: out[k]={'error':'no title match','candidates':[w.get('title') for w in d]}; continue
    inv=best.get('abstract_inverted_index'); ab=''
    if inv:
        pos=sorted((p,w) for w,ps in inv.items() for p in ps); ab=' '.join(w for _,w in pos)
    out[k]={'title':best['title'],'year':best.get('publication_year'),'doi':best.get('doi'),'abstract':ab}
    time.sleep(0.3)
json.dump(out,open(os.path.join(PAPER,'lit','refcheck_2026-12-10','abstracts.json'),'w'),indent=1,ensure_ascii=False)
print(sum(1 for v in out.values() if v.get('abstract')),'abstracts of',len(out))
