"""Einzelheiten je PR (Labels, Prüfungen, Reviews, Kommentare, Push) und alles mit „needs-ui-review“. Braucht prs.json, schreibt details.json."""
import json,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
KOPF='__typename number title state isDraft createdAt updatedAt author{login} labels(first:20){nodes{name}}'
OFFEN=KOPF+''' mergeable reviewDecision commits(last:1){nodes{commit{committedDate statusCheckRollup{state}}}}
 comments(last:15){nodes{createdAt bodyText author{__typename login}}} reviews(last:15){nodes{createdAt state bodyText author{__typename login}}}
 latestOpinionatedReviews(first:8){nodes{state createdAt author{login}}}
 reviewThreads(last:100){nodes{isResolved comments(first:1){nodes{author{__typename login}}} letzter:comments(last:1){nodes{createdAt bodyText author{__typename login}}}}}'''
ZU=KOPF+' closedAt commits(last:1){nodes{commit{committedDate}}} comments(last:10){nodes{createdAt author{__typename login}}}'
def gq(q):
    for i in range(5):
        r=subprocess.run(['gh','api','graphql','-f','query='+q],capture_output=True,text=True)
        try:
            d=json.loads(r.stdout)['data']
            if d and all(v is not None for v in d.values()): return d
        except Exception: pass
        time.sleep(1.5+i)  # GitHub meldet bei gleichzeitigen Abfragen kurz „rate limit“, obwohl Kontingent da ist
    print('Lücke',r.stdout[:120]); return {}
def suche(typ):
    out=[];c=''
    while True:
        s=gq('{search(query:"org:tangency-labs label:needs-ui-review is:open is:%s",type:ISSUE,first:100%s){pageInfo{hasNextPage endCursor} nodes{... on PullRequest{number repository{nameWithOwner}} ... on Issue{number title state createdAt updatedAt author{login} labels(first:20){nodes{name}} repository{nameWithOwner} comments(last:10){nodes{createdAt author{__typename login}}}}}}}'%(typ,c)).get('search')
        if not s: print('ERR Suche unvollständig'); return out
        out+=s['nodes']
        if not s['pageInfo']['hasNextPage']: return out
        c=',after:"%s"'%s['pageInfo']['endCursor']
def block(a):
    rp,felder,ns=a; o,n=rp.split('/')
    r=gq('{r:repository(owner:"%s",name:"%s"){%s}}'%(o,n,' '.join(f'p{x}:pullRequest(number:{x}){{{felder}}}' for x in ns))).get('r') or {}
    return [(f'{rp}#{v["number"]}',v) for v in r.values() if v]
if __name__=='__main__':
    P=json.load(open('prs.json'))
    with ThreadPoolExecutor(6) as ex:
        ui=ex.submit(suche,'pr'); ui_i=ex.submit(suche,'issue'); ui=ui.result(); ui_i=ui_i.result()
        auf={};zu={}
        for k,v in P.items():
            rp=k.split('|')[0]
            if rp == 'cadmpeg/cadmpeg': continue
            for p in v: (auf if p['state']=='OPEN' else zu).setdefault(rp,set()).add(p['number'])
        for x in ui: auf.setdefault(x['repository']['nameWithOwner'],set()).add(x['number'])
        J=[(rp,OFFEN,sorted(s)[i:i+12]) for rp,s in auf.items() for i in range(0,len(s),12)]+[(rp,ZU,sorted(s)[i:i+40]) for rp,s in zu.items() for i in range(0,len(s),40)]
        # --rest: nur nachholen, was im letzten Lauf fehlte. Sonst bei Lücken eine Minute warten, so lange gilt die Kurzzeitsperre von GitHub.
        E=json.load(open('details.json'))['prs'] if '--rest' in sys.argv else {}
        for runde in range(3):
            offen=[(rp,f,[n for n in ns if f'{rp}#{n}' not in E]) for rp,f,ns in J]; offen=[x for x in offen if x[2]]
            if not offen: break
            if runde: time.sleep(60)
            E.update(x for l in ex.map(block,offen) for x in l)
        # „mergeable“ rechnet GitHub erst auf Nachfrage aus, deshalb die unklaren noch einmal
        u={}
        for k,v in E.items():
            if v.get('mergeable')=='UNKNOWN': u.setdefault(k.split('#')[0],[]).append(v['number'])
        if u:
            time.sleep(3)
            for l in ex.map(block,[(rp,'number mergeable',ns[i:i+20]) for rp,ns in u.items() for i in range(0,len(ns),20)]):
                for k,v in l: E[k]['mergeable']=v['mergeable']
    soll=sum(len(s) for s in auf.values())+sum(len(s) for s in zu.values())
    if len(E)!=soll: print('ERR Einzelheiten unvollständig',len(E),soll)
    json.dump({'prs':E,'ui':[f"{x['repository']['nameWithOwner']}#{x['number']}" for x in ui],'ui_issues':ui_i},open('details.json','w'),ensure_ascii=False)
    print('Einzelheiten',len(E),'needs-ui-review PRs',len(ui),'Issues',len(ui_i))
