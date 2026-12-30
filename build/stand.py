import json,collections,datetime,re
from thema import T,SC,SX,FC,CA,PC,CM,ROOT
d=json.load(open('daten.json')); K={SC:'SC',SX:'SX',FC:'FC',CA:'CA',PC:'PC',CM:'CM'}
jetzt=datetime.datetime.now().astimezone()
def gilt(p): return p['l'] and (p['state']=='OPEN' or p['gelandet'])   # gelandet: gemergt, in scx auch mit „Merged into main“ geschlossen
def stufe(x):
    if x['state']=='closed': return 'fertig' if x['reason']=='COMPLETED' else 'weg'
    l=[p for p in x['prs'] if gilt(p)]
    if any(p['l']==2 and p['state']=='OPEN' for p in l): return 'loest'
    return 'teil' if l else 'ohne'
def prst(p):
    if p['state']=='open': return 'entwurf' if p['draft'] else 'ready'
    return 'gelandet' if p['gelandet'] else 'zurueck'
themen=[]
for t,name in T.items():
    i=[x for x in d['issues'] if x['t']==t and not x['sammel']]; c=collections.Counter(stufe(x) for x in i)
    p=collections.Counter(prst(x) for x in d['prs'] if x['t']==t); n=c['fertig']+c['loest']+c['teil']+c['ohne']
    themen.append({'id':t,'thema':name,'issues':n,'fertig':c['fertig'],'loest':c['loest'],'teil':c['teil'],'ohne':c['ohne'],
      'prozent_fertig':round(100*c['fertig']/n) if n else 0,'prozent_mit_pr':round(100*(c['fertig']+c['loest'])/n) if n else 0,
      'prs':p['ready']+p['entwurf']+p['gelandet'],'prs_offen':p['ready']+p['entwurf'],'prs_entwurf':p['entwurf'],'prs_gelandet':p['gelandet'],
      'sammel':' '.join(f'{K[r]}:{n}' for r,n in ROOT.get(t,[]))})
# Sum each author's PR diff once. Separately integrated patches are not GitHub merges.
def zeilen(projektdaten):
    result = {}
    seen = set()
    for key, pulls in projektdaten.items():
        repo = key.split('|')[0]
        counters = result.setdefault(repo, collections.Counter())
        for pr in pulls:
            identity = (repo, pr['number'])
            if identity in seen:
                raise ValueError(f'Doppelte PR-Zuordnung {identity}')
            seen.add(identity)
            if pr['mergedAt']:
                kind = 'merged'
            elif pr['state'] == 'OPEN':
                kind = 'offen'
            elif pr['gelandet']:
                kind = 'integriert'
            else:
                kind = 'geschlossen'
            for group in (kind, 'alle'):
                counters[group] += 1
                counters[group+'_plus'] += pr['additions']
                counters[group+'_minus'] += pr['deletions']
    return result

diffs = zeilen(json.load(open('prs.json')))
# Issues mit Code: Issues, eigene und fremde, zu denen ein eigener PR mit geänderten Zeilen gehört. Leere Claims zählen nicht.
CODE=set(); ZU=json.load(open('titel.json'))['issues']
for k,v in json.load(open('prs.json')).items():
    kz=K.get(k.split('|')[0])
    for p in v:
        if kz and p['additions']+p['deletions']: CODE|=set(ZU.get(f"{kz}:{p['number']}",[]))
EIGEN={f"{K[x['repo']]}:{x['n']}" for x in d['issues']}
repos=[]
for r in(SC,SX,FC,CA,PC):
    o=[x for x in d['issues'] if x['repo']==r and x['state']=='open']; p=collections.Counter(prst(x) for x in d['prs'] if x['repo']==r)
    L=lambda f:sum(any(gilt(p) and f(p) for p in x['prs']) for x in o)
    loc = diffs[r]
    groups = ('merged','integriert','offen','geschlossen','alle')
    stats = {'loc_'+g+suffix:loc[g+suffix] for g in groups for suffix in ('','_plus','_minus')}
    repos.append({**stats,'mit_code':sum(x[:2]==K[r] for x in CODE),'mit_code_eigen':sum(x[:2]==K[r] for x in CODE&EIGEN),'issues_gesamt':sum(x['repo']==r for x in d['issues']),'repo':r.split('/')[1],'issues':len(o),'mit_pr':L(lambda p:1),'mein_pr':L(lambda p:p['me']),'ohne_pr':len(o)-L(lambda p:1),
      'prs_offen':p['ready']+p['entwurf'],'prs_ready':p['ready'],'prs_entwurf':p['entwurf'],'prs_gelandet':p['gelandet'],'prs_zurueck':p['zurueck']})
code=[{'label':'thema.py','value':open('thema.py').read(),'type':'code','lang':'python'},{'label':'stand.py','value':open('stand.py').read(),'type':'code','lang':'python'}]
json.dump({'rows':themen,'meta':code},open('out/themen.json','w'),ensure_ascii=False)
json.dump({'rows':repos,'meta':code},open('out/repos.json','w'),ensure_ascii=False)
TI=json.load(open('titel.json')); art=lambda x:TI['titel'].get(x,{}).get('art')
h=json.load(open('hand.json')); N={t:n for t,n in T.items()}
active={p for x in h['sitzungen'] for p in (x['pr']+' '+x.get('issue','')).split()}
for x in h['warteschlange']:
    x.setdefault('ort', 'Cloud' if 'Cloud' in x['wer'] else 'offen')
    if x['wer']=='Codex' and not x.get('fest'): x['wer']=h['stand'][0].get('fuehrung',x['wer'])
    if x['pr'] and set(x['pr'].split()) <= active: x['aktiv']=True
h['warteschlange']=[x for x in h['warteschlange'] if not x.get('aktiv')]
# Show outstanding drafts even after a session returned its reservation.
listed=active|{key for x in h['warteschlange'] for key in x['pr'].split()}
for item in d['prs']:
    if item['repo']!=SC or item['state']!='open' or not item['draft']: continue
    key=f"SC:{item['n']}"
    if key in listed: continue
    label=item['title']
    reason='Zuständigkeit und nächsten Schritt prüfen'
    h['warteschlange'].append(dict(pr=key,t=item.get('t') or '-',kurz=label,was=label,aufgabe=label,wartet=reason,wartet_kurz=reason,wer='offen',ort='offen'))
    listed.add(key)
for k in('sitzungen','warteschlange'):
    reihenfolge = list(N)
    h[k].sort(key=lambda row: (int(row.get("auftrag") or 10**9), reihenfolge.index(row["t"]) if row["t"] in reihenfolge else len(reihenfolge)))
    for i,x in enumerate(h[k],1): x["nr"]=i
    for x in h[k]: assert x['t'] in N or x['t']=='-',x; x['thema']=N.get(x['t'],'Übergreifend')
for x in h['sitzungen']:     # PR und Issue in eigenen Spalten; „issue“ in hand.json geht vor
    r=x['pr'].split(); q=x.get('issue','').split() or [y for y in r if art(y)=='Issue']+[y for p in r for y in TI['issues'].get(p,[])]
    x['pr']=' '.join(y for y in r if art(y)!='Issue'); x['issue']=' '.join(dict.fromkeys(q))
for k in('sitzungen','warteschlange','termine','stand'): json.dump({'rows':h[k]},open(f'out/{k}.json','w'),ensure_ascii=False)
if __name__=='__main__':
    for x in d['issues']:
        l=[p for p in x['prs'] if gilt(p) and p['me']]
        if x['state']=='open' and not x['sammel'] and l and all(p['gelandet'] for p in l) and any(p['l']==2 for p in l):
            print('PRÜFEN, OB FERTIG:',x['repo'],x['n'],x['title'][:80],'gelandet',[p['n'] for p in l])
    for x in themen: print({k:v for k,v in x.items() if k not in('id',)})
    for x in repos: print(x)
