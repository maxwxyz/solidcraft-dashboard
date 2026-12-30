import json,subprocess
from integration import gelandet
from concurrent.futures import ThreadPoolExecutor
Q='''query($q:String!,$c:String){search(query:$q,type:ISSUE,first:60,after:$c){issueCount pageInfo{hasNextPage endCursor} nodes{... on PullRequest{number title state isDraft additions deletions createdAt closedAt mergedAt body headRefName comments(last:4){nodes{author{login} body}}}}}}'''
def g(q):
    out=[];c=None
    while True:
        a=['gh','api','graphql','-f','query='+Q,'-f','q='+q]+(['-f','c='+c] if c else [])
        r=subprocess.run(a,capture_output=True,text=True)
        answer=json.loads(r.stdout)
        if r.returncode or answer.get('errors'):
            raise RuntimeError('Unvollständige GitHub-Abfrage ' + q)
        d=answer['data']['search']
        out+=[n for n in d['nodes'] if n]
        if not d['pageInfo']['hasNextPage']:
            if len({x['number'] for x in out}) != d['issueCount']:
                raise RuntimeError('Unvollständige PR-Liste ' + q)
            return out
        c=d['pageInfo']['endCursor']
repos=['tangency-labs/solidcraft','tangency-labs/scx','tangency-labs/fieldcraft','NeoTech/Camcraft','tangency-labs/pcbcraft']
jobs={(r,s):f'repo:{r} is:pr author:maxwxyz is:{s}' for r in repos for s in ('open','merged','unmerged is:closed')}
with ThreadPoolExecutor(2) as ex: res=dict(zip(jobs,ex.map(g,jobs.values())))
# SCX schließt PRs auch nach separater Integration. Nur die bestätigte PR als gelandet zählen.
for (r,s),v in res.items():
    for p in v:
        p['gelandet']=gelandet(r,p)
        p.pop('comments')
json.dump({f'{r}|{s}':v for (r,s),v in res.items()},open('prs.json','w'))
for k,v in res.items(): print(k,len(v))
