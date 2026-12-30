"""Titel und Zustand aller Issues und PRs, die das Dashboard verlinkt, und die Issues hinter den PRs. Schreibt titel.json."""
import json,re,subprocess,sys
from thema import SC,SX,FC,CA,PC,CM,ROOT
K={SC:'SC',SX:'SX',FC:'FC',CA:'CA',PC:'PC',CM:'CM'}; R={v:k for k,v in K.items()}
d=json.load(open('daten.json')); P=json.load(open('prs.json')); I=json.load(open('issues2.json')); h=json.load(open('hand.json'))
ref=lambda r,n:f'{K[r]}:{n}'
T={}
def pz(state,draft,gel): return 'gelandet' if gel else 'zurückgezogen' if state.upper()!='OPEN' else 'Entwurf' if draft else 'offen'
for x in d['prs']: T[ref(x['repo'],x['n'])]={'art':'PR','titel':x['title'],'zustand':pz(x['state'],x['draft'],x['gelandet'])}
for x in d['issues']: T[ref(x['repo'],x['n'])]={'art':'Issue','titel':x['title'],'zustand':'offen' if x['state']=='open' else 'nicht geplant' if x['reason']=='NOT_PLANNED' else 'umgesetzt'}
for v in I.values():      # PRs anderer, die GitHub am Issue zeigt
    for n in v:
        for t in n['timelineItems']['nodes']:
            p=t.get('source') or {}
            if p.get('__typename')=='PullRequest' and p['repository']['nameWithOwner'] in K:
                T.setdefault(ref(p['repository']['nameWithOwner'],p['number']),{'art':'PR','titel':p['title'],'zustand':pz(p['state'],p['isDraft'],p['state']=='MERGED')})
# Issues hinter jedem PR: erst die eigenen mit Verweis, dazu die im PR-Text direkt genannten
E=r'(?:https://github\.com/)?(?:[\w.-]+/[\w.-]+)?(?:#|/issues/)\d+'
KW=re.compile(r'(?i)\b(?:fix(?:e[sd])?|close[sd]?|resolve[sd]?|part of|implements?|step (?:\d+ )?(?:of|for)|towards)\b:?\s+('+E+r'(?:(?:\s*(?:,|and|&)\s*)+'+E+')*)')
EIN=re.compile(r'(?:https://github\.com/)?([\w.-]+/[\w.-]+)?(?:#|/issues/)(\d+)')
Z={}; L={}; sammel={ref(x['repo'],x['n']) for x in d['issues'] if x['sammel']}
for x in d['issues']:
    for p in x['prs']:
        if p['l'] and p['repo'] in K:
            Z.setdefault(ref(p['repo'],p['n']),[]).append(ref(x['repo'],x['n']))
            if p['l']==2: L.setdefault(ref(p['repo'],p['n']),set()).add(ref(x['repo'],x['n']))
for k,v in P.items():
    rp=k.split('|')[0]
    for p in v:
        z=Z.setdefault(ref(rp,p['number']),[])
        for m in KW.finditer(p.get('body') or ''):
            for r,n in EIN.findall(m.group(1)):
                r=r or rp
                if r not in K: continue
                if ref(r,n) not in z: z.append(ref(r,n))
                if m.group(0)[:3].lower() in('fix','clo','res'): L.setdefault(ref(rp,p['number']),set()).add(ref(r,n))
# Was noch fehlt, in einer Abfrage holen
such=set()
for t,l in ROOT.items(): such|={ref(r,n) for r,n in l}
for k in('sitzungen','warteschlange'):
    for x in h[k]:
        for f in('pr','issue'): 
            for y in (x.get(f) or '').split(): such.add(y); such|=set(Z.get(y,[]))
for l in Z.values(): such|=set(l)
for x in d['issues']: such|={ref(p['repo'],p['n']) for p in x['prs'] if p['l'] and p['repo'] in K}
fehlt=sorted(x for x in such-set(T) if not x.startswith('CM:'))
if fehlt:
    g={}
    for x in fehlt: g.setdefault(x[:2],[]).append(x[3:])
    q='{'+' '.join(f'{k}:repository(owner:"{R[k].split("/")[0]}",name:"{R[k].split("/")[1]}"){{'+' '.join(f'n{n}:issueOrPullRequest(number:{n}){{__typename ... on Issue{{title state stateReason}} ... on PullRequest{{title state isDraft}}}}' for n in v)+'}' for k,v in g.items())+'}'
    for warte in (0,5):      # GitHub meldet das Limit manchmal kurz zu früh
        import time; time.sleep(warte)
        a=json.loads(subprocess.run(['gh','api','graphql','-f','query='+q],capture_output=True,text=True).stdout or '{}').get('data') or {}
        if a: break
    if not a:                    # GraphQL-Kontingent leer: einzeln über REST, das zählt getrennt
        from concurrent.futures import ThreadPoolExecutor
        def rest(x):
            k,n=x.split(':'); r=subprocess.run(['gh','api',f'repos/{R[k]}/issues/{n}'],capture_output=True,text=True)
            try: o=json.loads(r.stdout)
            except ValueError: return x,'?'
            if 'title' not in o: return x,None
            p=o.get('pull_request')
            if p: return x,{'__typename':'PullRequest','title':o['title'],'state':'MERGED' if p.get('merged_at') else o['state'].upper(),'isDraft':o.get('draft',False)}
            return x,{'__typename':'Issue','title':o['title'],'state':o['state'].upper(),'stateReason':(o.get('state_reason') or '').upper()}
        if len(fehlt)>400: sys.exit('ERR Titel nicht geholt')
        with ThreadPoolExecutor(8) as e: erg=list(e.map(rest,fehlt))
        if any(o=='?' for _,o in erg): sys.exit('ERR Titel nicht geholt')
        for x,o in erg: a.setdefault(x[:2],{})['n'+x[3:]]=o
    for k,v in a.items():
        for n,o in (v or {}).items():
            if not o: continue
            T[f'{k}:{n[1:]}']={'art':'PR','titel':o['title'],'zustand':pz(o['state'],o['isDraft'],o['state']=='MERGED')} if o['__typename']=='PullRequest' else {'art':'Issue','titel':o['title'],'zustand':'offen' if o['state']=='OPEN' else 'nicht geplant' if o['stateReason']=='NOT_PLANNED' else 'umgesetzt'}
def issues(p):
    z=[x for x in Z.get(p,[]) if T.get(x,{}).get('art')=='Issue']
    return [x for x in z if x not in sammel] or z
json.dump({'titel':T,'issues':{p:issues(p) for p in Z},
  'loest':{p:[x for x in z if x in L.get(p,())] for p,z in Z.items()},'teil':{p:[x for x in z if x not in L.get(p,()) and T.get(x,{}).get('art')=='Issue'] for p,z in Z.items()}},open('titel.json','w'),ensure_ascii=False)
print('Titel',len(T),'nachgeholt',len(fehlt),'ohne Titel',sorted(such-set(T)))
