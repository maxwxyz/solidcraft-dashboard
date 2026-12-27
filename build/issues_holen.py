import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
Q='''query($q:String!,$c:String){search(query:$q,type:ISSUE,first:25,after:$c){issueCount pageInfo{hasNextPage endCursor} nodes{... on Issue{number title state stateReason createdAt closedAt body labels(first:12){nodes{name}} parent{number} subIssues(first:60){nodes{number state title}} closedByPullRequestsReferences(first:10,includeClosedPrs:true){nodes{number state author{login}}} timelineItems(first:100,itemTypes:[CROSS_REFERENCED_EVENT]){nodes{... on CrossReferencedEvent{source{__typename ... on PullRequest{number state isDraft title body author{login} repository{nameWithOwner}} ... on Issue{number state repository{nameWithOwner}}}}}}}}}}'''
def g(q):
    out=[];c=None
    while True:
        a=['gh','api','graphql','-f','query='+Q,'-f','q='+q]+(['-f','c='+c] if c else [])
        r=subprocess.run(a,capture_output=True,text=True); 
        try: d=json.loads(r.stdout)['data']['search']
        except Exception as exc: raise RuntimeError('Unvollständige GitHub-Abfrage '+q) from exc
        out+=[n for n in d['nodes'] if n]
        if not d['pageInfo']['hasNextPage']: return out
        c=d['pageInfo']['endCursor']
repos=['tangency-labs/solidcraft','tangency-labs/scx','tangency-labs/fieldcraft','NeoTech/Camcraft','tangency-labs/pcbcraft']
jobs={(r,s):f'repo:{r} is:issue author:maxwxyz is:{s}' for r in repos for s in ('open','closed')}
with ThreadPoolExecutor(8) as ex: res=dict(zip(jobs,ex.map(g,jobs.values())))
json.dump({f'{r}|{s}':v for (r,s),v in res.items()},open('issues2.json','w'))
for k,v in res.items():
    pr=lambda n:[t['source'] for t in n['timelineItems']['nodes'] if t.get('source',{}).get('__typename')=='PullRequest']
    w=[n for n in v if pr(n)]; m=[n for n in v if any((p['author'] or {}).get('login')=='maxwxyz' for p in pr(n))]
    print(k,len(v),'mit PR',len(w),'mit meinem PR',len(m))
