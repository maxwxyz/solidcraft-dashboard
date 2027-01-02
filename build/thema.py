import json,re,collections,subprocess
def r(s):
    o=set()
    for p in s.replace(' ','').split(','):
        if not p: continue
        a,_,b=p.partition('-'); o|=set(range(int(a),int(b or a)+1))
    return o
T=collections.OrderedDict([
('scx','scx, der neue Kernel'),('insp','Inspect'),('pmi','PMI und Zeichnungen'),('tol','Toleranzrechnung'),('step','STEP AP242 und Austausch'),('gsd','3D-Kurven und Flächen'),('konst','Konstruktionsgeometrie und Schwerpunkt'),('mod','Rippen, Rundungen und Formteile'),('late','Späte Änderungen und Baugruppen'),('kin','Kinematik und Gelenkgetriebe'),('pub','Publications und benannte Schnittstellen'),('ds','UI: Design System, Eingabefelder und Ziehgriffe'),('eng','Engineering Review und Maschinenelemente'),('norm','Standards'),('re','Reverse Engineering'),('move','Transform, Move und Align'),('sign','Richtige Zeichen'),('view','Ansicht, Navigation und Farben'),('render','Render'),('skiz','Skizze'),('qual','Fehler aus der Code-Prüfung'),('fc','Fieldcraft · CAE und CAx'),('ca','Camcraft · CAM'),('pc','PCBcraft · Elektronik')])
SC='tangency-labs/solidcraft'; SX='tangency-labs/scx'; FC='tangency-labs/fieldcraft'; CM='cadmpeg/cadmpeg'
CA='NeoTech/Camcraft'; PC='tangency-labs/pcbcraft'
ANALYSE={FC:'fc',CA:'ca',PC:'pc'}
IM={SC:{
'scx':r('35378'),
'step':r('46589,46590,46170,46169,46165,46163,45856,45755,45414,45426-45434,45392-45396,44767,44766,44733,44646,44669,43288,42895,42873,42346,42351,42353,42355,42357-42362,42366-42371,41641-41643,41584,36561,36562,36564,36565,36631-36637,36639-36644,36646-36648,37706,39239,39233-39236,38932-38934,40820-40826,39295,37879,36921,38195,39407,39408,37724'),
'pmi':r('46917,46782,46780,46779,46778,46383,46072,44980,44981,44968,44848,45607,44825,44728,44085,42896,42876,42373,42237,36548-36556,36558-36560,36566,36625-36630,36649,38801,39134,39544,39568,37702-37705,39424'),
'tol':r('36583,36586-36588,36590-36593,36599-36601,36603-36606,36609-36612,36658,40190'),
'norm':r('46783,40773-40781'),
 'insp':r('46082,46060,45709,45711,45318,45085,45043,45016,45010,44982,44972,44973,44920,44921,44841,44835,44809,44803,44748,44735,44734,44722,44717,33461,14555,42209,5912,10998,14145,36183,36614,36653,41997,41441,41443,41444,36392,36508,36510,36652,37678,37679,37691,37701,37717-37720,37731,37732,37734,37735,37739,37750,39276-39278,39280-39291,39150,39158,38920,40153,40154,40207,40895,40896,40930,44065'),
'move':r('46134,45987,45829,45830,41665,36162,41464,41465,37728,37736-37738,39475,39481,40872'),
're':r('46294-46296,45390,44724,36509,37754-37756,37825-37831,37833-37836,39293,39294,39296,39298'),
'ds':r('45505,45946,45947,45374-45376,44977,44949,44905,44885,34966,33802,26605,41423,39149,39151,39153-39156,39159,39161,39314-39321,40242,40243,40625,36466,38913,41195,41259-41270,41358,41397,41421,41422,41428'),
'gsd':r('45142,44849,45220,44879,44880,44727,44708,35415,34997,36473,36768,39396,40197-40206,40208,44226,44263,44508'),
'konst':r('47034,46961,46432,41452,36615,36618-36623,46281'),
'mod':r('47036,47037,46794,46731,46730,46195,46106,46062,45672,45143,45094,45002,44750,44749,44719,44720,41582,41634,36397,36419,36462,36490-36498,36512,36517,36518,36557,36666-36672,37693-37696,37699,37700,39109,39381,44490'),
'view':r('46770,46569,46160,46114,45421,41450,36351,36375,36401,36854,36863,36879,37692,37715,37843-37846,37912,37935,38903-38905,40301,40987'),
'render':r('46404,46405,45740,45621-45625,45633,45646-45651,45653,45656,45677,45679-45682,45714,39157,45060,45218,33454,20306,20307,3151,25789,30301,29428,5763,620,29681'),'kin':r('45268,45515,45516,44939,44942'),'pub':r('44937,45437'),'skiz':r('45442,45065,44754-44756,44725,44694,41399,41400'),'sign':r('46151,36515,40330-40335'),'late':r('45338,45284,45064,45042,45000,44999,44983,44971,44791,44731,44730,44726,44723,43281,43290,41583,39267-39272,36919,37710,44138,44140,44141,44143,44183,44185,44231,44337'),
'eng':r('41981,36650,36651,36655-36657,36659,36661-36663'),
'qual':r('39367-39377,39383-39395,39397-39406,39409-39416,40535')},
SX:{'scx':r('4194,4164,3841,3982,3981,3475,2383,2385-2387,2391-2392,2374-2376,1987,969,971,995-996,1004-1005,1021-1025,1034,1036-1038,929,931-933,935-941,175,506,788,798,805,825,845,876,889,35,287,417-436,521-526,560-562,610,635-658,669,694,698,700-705,718,721,722,738-744,753,762')},
FC:{'fc':r('1647,1779-1792,1849')},CM:{'pmi':r('4949,4952,4953'),'step':r('4945-4948,4950,4951,4954-4962,5323,5324')}}
PM={SC:{
'scx':r('43857,43925-43926'),
'step':r('46167,46168,44669,43301,41646-41648,41587,38945,39072,39075,39524,39704,39705,40225,40226,40238,40249,40278,40279,38198,38944,38947,39575,40678,40761-40763,40769,40815,40829-40831,40860,40881,40894,40900,40949,40970,40971,40996,41008,41012,41224'),
'pmi':r('46898,45841,45842,44968,42072-42075,38806,38946,38951,39047,39068,39140,39179,39513,39549,39563,39564,39701,39703,39430,40676,40677,40681,40933,40943,40964,40980,41024'),
'tol':r('39603,40178,40179,40280,40281,40292,40295-40297,40357-40361'),
'insp':r('46793,44989,44920,44921,43744,43686,43688,43644,43261,43267,42213,42012,36393,36514,37712,37892,39706,40157,40164,40166,40181,40194,40235,40421,40219,40227,40231,40282,40558,40559,36470,37752,40706,40727,40885,40926,40931,40948,40765,40997,41010'),
'move':r('46153,46135,45831,45832,42258,41666,41478,41479,41466,41467,37748,37749,37751,37763,38893,39559,40139,40162,40498,40499,40874,40955'),
'render':r('46155-46159'),'re':r('45836-45840,37894,39573,39574,40137,40138,40634,39571,39572,39576,41217'),
'ds':r('45505,44617,44644,41497,41496,41424,41405,41406,41407,41404-41408,41425,41426,41431,39172-39174,39683,39692,40135,40136,40141,40150,40220,40221,40475,40476,40626,38914,36471,36484,41157,41203'),
'gsd':r('36475,36770,40232-40234,44263'),'konst':r('47035,46962,36624,40308-40310'),
'mod':r('47038,47039,46858,46882,41586,36394,36396,36441,36465,36500-36502,36505,36580,36693-36697,36398,36400,36499,36503,36519,36563,39145'),
'view':r('46161,42090,36352,36373,36379,36402,36893,36894,37711,37875,37910,37936,38907,40395,36892,37913'),
'late':r('41585,43302,43305-43307'),'sign':r('36516,40339-40342,40366,45453-45455'),'qual':r('40537')},
SX:{},FC:{'fc':r('1793-1799')},CM:{}}
ROOT={'render':[(SC,29681)],'norm':[(SC,40773)],'scx':[(SX,436),(SX,526),(SX,635),(SX,704)],'step':[(SC,13736),(SC,45396)],'pmi':[(SC,18275)],'tol':[(SC,36583)],'insp':[(SC,39276)],'move':[],'re':[(SC,37825)],'ds':[(SC,39161),(SC,39314),(SC,41259)],'gsd':[(SC,40208)],'sign':[(SC,40330)],'late':[(SC,39267)],'eng':[(SC,36614)],'fc':[(FC,1792)]}
SAMMEL={key for group in ROOT.values() for key in group}
def topic(M,repo,n,d=None):
    if repo in ANALYSE: return ANALYSE[repo]
    h=[t for t,s in M[repo].items() if n in s]
    assert len(h)<=1,(repo,n,h)
    return h[0] if h else d
KW=re.compile(r'(?i)\b(fix(?:e[sd])?|close[sd]?|resolve[sd]?|part of|implements?|step (?:\d+ )?(?:of|for)|towards|first part of|belongs to)\b[^\n]{0,160}')
def link(repo,n,p):
    """2 = löst das Issue, 1 = Teil davon, 0 = nur erwähnt"""
    b=p.get('body') or ''; pr=p['repository']['nameWithOwner']; pat=re.compile((r'(?<![\w/])#%d\b|'%n if pr==repo else '')+re.escape(repo)+r'(?:#|/issues/)%d\b'%n)
    best=0
    if pat.search(p.get('title') or ''): best=1
    for m in KW.finditer(b):
        if pat.search(m.group(0)):
            k=m.group(1).lower(); best=max(best,2 if k[:3] in('fix','clo','res') else 1)
    return best
if __name__=='__main__':
    I=json.load(open('issues2.json')); P=json.load(open('prs.json'))
    out=[]; GEL={(k.split('|')[0],p['number']):p['gelandet'] for k,v in P.items() for p in v}
    for rp in (SC,SX,FC,CA,PC):
        for s in('open','closed'):
            for n in I[rp+'|'+s]:
                t=topic(IM,rp,n['number'],'scx' if rp==SX else None)
                if not t: print('OHNE THEMA',rp,n['number'],n['title'][:70]); t='qual'
                prs={}
                for x in n['timelineItems']['nodes']:
                    p=x.get('source') or {}
                    if p.get('__typename')!='PullRequest': continue
                    l=link(rp,n['number'],p)
                    prs[(p['repository']['nameWithOwner'],p['number'])]={'repo':p['repository']['nameWithOwner'],'n':p['number'],'state':p['state'],'draft':p['isDraft'],'me':(p['author'] or {}).get('login')=='maxwxyz','l':l}
                for c in n['closedByPullRequestsReferences']['nodes']:
                    q=prs.setdefault((rp,c['number']),{'repo':rp,'n':c['number'],'state':c['state'],'draft':False,'me':(c['author'] or {}).get('login')=='maxwxyz','l':2}); q['l']=2
                # Eigene PRs auch über ihren eigenen Text zuordnen, GitHub zeigt nicht jeden Verweis.
                for k,v in P.items():
                    if k.split('|')[0]!=rp: continue
                    for p in v:
                        l=link(rp,n['number'],{**p,'repository':{'nameWithOwner':rp}})
                        if l and (rp,p['number']) not in prs: prs[(rp,p['number'])]={'repo':rp,'n':p['number'],'state':'MERGED' if k.endswith('|merged') else p['state'],'draft':p['isDraft'],'me':True,'l':l}
                for q in prs.values(): q['gelandet']=GEL.get((q['repo'],q['n']),q['state']=='MERGED')
                out.append({'repo':rp,'n':n['number'],'title':n['title'],'state':s,'reason':n.get('stateReason'),'t':t,'sammel':(rp,n['number']) in SAMMEL,'prs':list(prs.values())})
    prs=[]
    for k,v in P.items():
        rp,s=k.split('|')
        if rp == CM: continue
        for p in v:
            t=topic(PM,rp,p['number'],'scx' if rp==SX else None)
            if not t: t=next((x['t'] for x in out if x['repo']==rp and not x['sammel'] and any(q['repo']==rp and q['n']==p['number'] for q in x['prs'])),None)   # sonst das Thema des Issues
            if not t: print('PR OHNE THEMA',rp,p['number'],p['title'][:70]); t='qual'
            prs.append({'repo':rp,'n':p['number'],'title':p['title'],'state':s,'gelandet':p['gelandet'],'draft':p['isDraft'],'t':t})
    json.dump({'issues':out,'prs':prs},open('daten.json','w'))
    ge=lambda s:{'reason':collections.Counter(x['reason'] for x in out if x['state']=='closed' and x['repo']==s)}
    for s in(SC,SX): print(s,ge(s))
    for rp in(SC,SX,FC,CA,PC):
        o=[x for x in out if x['repo']==rp and x['state']=='open']
        L=lambda f:len([x for x in o if any(f(p) for p in x['prs'])])
        print(rp,len(o),'jede Erwähnung',L(lambda p:1),'verlinkt',L(lambda p:p['l']),'davon meine',L(lambda p:p['l'] and p['me']),'offen',L(lambda p:p['l'] and p['state']=='OPEN'),'meine offen',L(lambda p:p['l'] and p['me'] and p['state']=='OPEN'),'löst',L(lambda p:p['l']==2 and p['state']=='OPEN'))
    print([ (x['n'],x['reason']) for x in out if x['state']=='closed' and x['reason']!='COMPLETED'])
    print('nur erwähnt, eigener PR:',[(x['n'],[p['n'] for p in x['prs'] if p['me'] and not p['l']]) for x in out if x['state']=='open' and x['repo']==SC and not any(p['l'] for p in x['prs']) and any(p['me'] for p in x['prs'])])
