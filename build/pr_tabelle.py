"""Rechnet out/prliste.json (alle PRs von Max), out/uireview.json („needs-ui-review“) und out/eintraege.json (Titel und Listen je Thema)."""
import json,re,collections
from thema import T as TH,SC,SX,FC,CM
from stand import stufe,gilt,K,code
ICH='maxwxyz'; R={v:k for k,v in K.items()}
d=json.load(open('daten.json')); P=json.load(open('prs.json')); D=json.load(open('details.json')); TI=json.load(open('titel.json')); h=json.load(open('hand.json'))
E=D['prs']; T=TI['titel']; HAND=h.get('pr_hand',{})
ref=lambda r,n:f'{K[r]}:{n}'
wer=lambda a:(a or {}).get('login') or 'gelöschtes Konto'
bot=lambda a:(a or {}).get('__typename')=='Bot' or wer(a) in('coderabbitai','chatgpt-codex-connector','github-actions')
CI={'SUCCESS':'grün','FAILURE':'rot','ERROR':'rot','PENDING':'läuft','EXPECTED':'läuft'}
sitz={}
for x in json.load(open('out/sitzungen.json'))['rows']:
    for p in x['pr'].split(): sitz.setdefault(p,x['ort'])
koerper={}
for k,v in P.items():
    for p in v: koerper[ref(k.split('|')[0],p['number'])]=(k.split('|')[0],re.sub(r'<!-- This is an auto-generated comment: release notes by coderabbit.*?end of auto-generated comment: release notes by coderabbit\.ai -->','',p.get('body') or '',flags=re.S))
NR=re.compile(r'(?:https://github\.com/)?([\w.-]+/[\w.-]+)?(?:#|/pull/|/issues/)(\d+)\b')
nennt={k:{ref(r or rp,n) for r,n in NR.findall(b) if (r or rp) in K} for k,(rp,b) in koerper.items()}
baut={k:[ref(r or rp,n) for m in re.finditer(r'(?i)\b(?:builds on|stacked on|based on|depends on|on top of)\b[^\n.;]{0,60}',b) for r,n in NR.findall(m.group(0)) if (r or rp) in K] for k,(rp,b) in koerper.items()}
# Die Maintainer sagen im Kommentar zu, nicht über den Review-Knopf. Der Wortlaut entscheidet.
JA=re.compile(r"(?i)\bapproved\b|good to go|nothing (?:is |else )?(?:left|needed|more)|nothing (?:else )?for you to do|don.t need to do anything|no open points|found no(?:thing| fault)|nothing (?:in it |here )?(?:needs )?to (?:change|add|fix)|(?:it|this|that|the merge) is right|does it right|reads right|no fix to ask for|in line to be merged|can go in|ready from my side|careful (?:fix|work|piece)|still good|(?:reviewed and|is|are) accepted|nothing you need to do|everything I asked for is in|last point from the review is done|actual: (?:yes|it does|so it is|unchanged|that is what it does|with(?:in)?\b)")
NEIN=re.compile(r'(?i)must fix\s*:|must[- ]fix (?:before|point|item)|please (?:fix|change|correct)|one case is left|before (?:this|it) can go in|needs? (?:a|one) (?:change|fix)|not ready|(?:has|have) to be fixed|to be fixed first')
def ton(x):
    for y in(x[:350],x):     # der Anfang sagt das Urteil, der Rest nur im Zweifel
        if NEIN.search(y): return 'nein'
        if JA.search(y): return 'ja'
    return ''
def gespraech(v):
    """Alle Wortmeldungen: (Zeit, wer, Bot?, Ton)"""
    f=lambda c:(c['createdAt'],wer(c['author']),bot(c['author']),ton(c.get('bodyText') or ''))
    g=[f(c) for c in v['comments']['nodes']]+[f(c) for c in (v.get('reviews') or {}).get('nodes',[]) if c['createdAt'] and (c.get('bodyText') or c['state']!='COMMENTED')]
    for t in (v.get('reviewThreads') or {}).get('nodes',[]): g+=[f(c) for c in t['letzter']['nodes']]
    return sorted(g)
def basis(v):
    g=[x for x in gespraech(v) if not x[2]]; c=v['commits']['nodes']; c=c[0]['commit'] if c else {}
    offen=v['state']=='OPEN'
    op=[x for x in (v.get('latestOpinionatedReviews') or {}).get('nodes',[]) if wer(x['author'])!=ICH]
    aend=[x for x in op if x['state']=='CHANGES_REQUESTED']; push=c.get('committedDate') or ''
    # letztes Urteil eines anderen; ein späterer Push von uns heißt: neuer Stand, noch nicht wieder angesehen
    u=[x for x in g if x[1]!=ICH and x[3]]+[(x['createdAt'],wer(x['author']),False,'ja') for x in op if x['state']=='APPROVED']; u=max(u) if u else None
    lab=[l['name'] for l in v['labels']['nodes']]; ja=bool(u and u[3]=='ja') or not u and ('approved-for-ci' in lab or 'ready to merge' in lab); neu=bool(u and push>u[0])
    urteil='Änderung verlangt' if (u and u[3]=='nein' or aend and not (u and u[3]=='ja' and u[0]>aend[-1]['createdAt'])) and not neu else 'angenommen, neuer Stand' if ja and neu else 'angenommen' if ja else 'offen'
    return {'ci':CI.get((c.get('statusCheckRollup') or {}).get('state'),'keine') if offen else '','review':urteil if offen else '',
      'konflikt':{'CONFLICTING':'ja','MERGEABLE':'nein'}.get(v.get('mergeable'),'unklar') if offen else '',
      'labels':', '.join(sorted(l['name'] for l in v['labels']['nodes'])),'erstellt':v['createdAt'],'push':c.get('committedDate') or '',
      'kommentar':g[-1][0] if g else '','kommentar_von':g[-1][1] if g else '','letzte':v['updatedAt']},g,aend,u
def lage(id,v,b,g,aend,u):
    """Wer ist dran, was ist der nächste Schritt?"""
    if id in HAND: return HAND[id]
    lab=b['labels'].split(', '); fremd=[x for x in g if x[1]!=ICH]; ich=max([x[0] for x in g if x[1]==ICH]+[b['push'],''])
    th=[t for t in v['reviewThreads']['nodes'] if not t['isResolved'] and t['comments']['nodes']]
    off=lambda t:wer(t['letzter']['nodes'][-1]['author'])!=ICH
    mensch=[t for t in th if not bot(t['comments']['nodes'][0]['author']) and off(t)]; hin=[t for t in th if bot(t['comments']['nodes'][0]['author']) and off(t)]
    if v['isDraft']: return ['Wir','Fertigstellen und auf Ready stellen']
    ja=b['review']=='angenommen'; seit=u[0] if u else ''
    if b['review']=='Änderung verlangt' and (u or (aend[-1]['createdAt'],))[0]>max([x[0] for x in g if x[1]==ICH]+['']): return ['Wir','Änderung für '+(u[1] if u and u[3]=='nein' else wer(aend[-1]['author']))+' umsetzen']
    if id[:2]=='SX': return ['Maintainer','Übernahme in main']
    if b['ci']=='rot': return ['Wir','Rote Prüfung beheben']
    if mensch and not ja: return ['Wir',f'{len(mensch)} Rückfrage'+('n' if len(mensch)>1 else '')+' beantworten']
    if fremd and fremd[-1][0]>ich and not fremd[-1][3]: return ['Wir','Kommentar von '+fremd[-1][1]+' ansehen']
    if ja: hin=[t for t in hin if t['letzter']['nodes'][-1]['createdAt']>seit]
    if hin: return ['Wir',f'{len(hin)} Bot-Hinweis'+('e' if len(hin)>1 else '')+' bearbeiten']
    if b['konflikt']=='ja': return ['Maintainer','Maintainer lösen Konflikt'+(' und UI-Review' if 'needs-ui-review' in lab else '')]
    vor=[x for x in baut.get(id,[]) if x!=id and T.get(x,{}).get('art')=='PR' and T[x]['zustand'] in('offen','Entwurf')]
    ui=' und UI-Review' if 'needs-ui-review' in lab else ''
    if vor: return ['Maintainer','Erst '+' und '.join(x[3:] for x in dict.fromkeys(vor))+' landen']
    if ja: return ['Maintainer','UI-Review' if ui else 'Volle Tests, dann landen']
    if 'neuer Stand' in b['review'] or b['review']=='Änderung verlangt': return ['Maintainer','Neuen Stand prüfen'+ui]
    return ['Maintainer','CI läuft, danach Review'+ui if b['ci']=='läuft' else 'Review'+ui]
liste=[]
for x in d['prs']:
    id=ref(x['repo'],x['n']); v=E[f"{x['repo']}#{x['n']}"]; b,g,aend,u=basis(v); offen=v['state']=='OPEN'
    st=('Entwurf' if v['isDraft'] else 'Ready') if offen else 'gelandet' if x['gelandet'] else 'zurückgezogen'
    w,s=lage(id,v,b,g,aend,u) if offen else ['','']
    rel={y for y in nennt.get(id,()) if T.get(y,{}).get('art')=='PR'}|{k for k,z in nennt.items() if id in z}; rel.discard(id)
    liste.append({'id':id,'nr':x['n'],'repo':x['repo'].split('/')[1],'titel':v['title'],'status':st,'wartet':w,'schritt':s+(' · läuft: '+sitz[id] if offen and id in sitz else ''),
      'thema':TH[x['t']],'loest':' '.join(TI['loest'].get(id,[])),'teil':' '.join(TI['teil'].get(id,[])),'prs':' '.join(sorted(rel,key=lambda y:(y[:2]!=id[:2],-int(y[3:])))),
      'ci':b['ci'],'review':b['review'],'konflikt':b['konflikt'],'hinweise':sum(not t['isResolved'] for t in v['reviewThreads']['nodes']) if offen else 0,
      **{k:b[k] for k in('labels','erstellt','push','kommentar','kommentar_von','letzte')}})
ui=[]
for k in D['ui']:
    v=E[k]; rp,n=k.split('#'); b,*_=basis(v)
    ui.append({'id':ref(rp,n),'nr':int(n),'art':'PR','titel':v['title'],'autor':wer(v['author']),'status':'Entwurf' if v['isDraft'] else 'Ready',**{k:b[k] for k in('ci','review','konflikt','labels','erstellt','push','kommentar','kommentar_von','letzte')}})
for v in D['ui_issues']:
    g=[(c['createdAt'],wer(c['author'])) for c in v['comments']['nodes'] if not bot(c['author'])]
    ui.append({'id':ref(v['repository']['nameWithOwner'],v['number']),'nr':v['number'],'art':'Issue','titel':v['title'],'autor':wer(v['author']),'status':'offen','ci':'','review':'','konflikt':'','labels':', '.join(sorted(l['name'] for l in v['labels']['nodes'])),
      'erstellt':v['createdAt'],'push':'','kommentar':g[-1][0] if g else '','kommentar_von':g[-1][1] if g else '','letzte':v['updatedAt']})
ein={k:{'id':k,**v,'t':'','stufe':'','prs':''} for k,v in T.items()}
for x in d['issues']:
    if x['sammel']: continue
    s=stufe(x); e=ein[ref(x['repo'],x['n'])]; e['t']=x['t']; e['stufe']='' if s=='weg' else s
    e['prs']=' '.join(ref(p['repo'],p['n']) for p in sorted((p for p in x['prs'] if gilt(p) and p['repo'] in K),key=lambda p:(p['state']!='OPEN',-p['l'],-p['n'])))
meta=code+[{'label':f,'value':open(f).read(),'type':'code','lang':'python'} for f in('pr_tabelle.py','titel_holen.py','pr_details.py')]
for n,r in(('prliste',liste),('uireview',ui),('eintraege',list(ein.values()))): json.dump({'rows':r,'meta':meta},open(f'out/{n}.json','w'),ensure_ascii=False)
if __name__=='__main__':
    o=[x for x in liste if x['status'] in('Ready','Entwurf')]
    print('PRs',len(liste),'offen',len(o),dict(collections.Counter(x['wartet'] for x in o)),'needs-ui-review',len(ui),'eigene',sum(x['autor']==ICH for x in ui))
