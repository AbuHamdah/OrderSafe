import argparse,json,pathlib
from fi.alk.evals import evaluate
ap=argparse.ArgumentParser()
ap.add_argument('paths',nargs='+')
args=ap.parse_args()
for s in args.paths:
 p=pathlib.Path(s); d=json.loads(p.read_text(encoding='utf-8-sig')); rows=[]
 for c in d['cases']:
  actual=c.get('quote',{}).get('status','missing')
  expected='ready' if c['expectedReady'] else 'review'
  res=evaluate('contains',output='status='+actual,keyword='status='+expected,engine='local')
  rows.append({'id':c['id'],'actual':actual,'expected':expected,'score':res.score,'passed':res.passed,'status':res.status,'reason':res.reason})
 result={'engine':'Future AGI Agent Learning Kit 0.3.8 local contains','scope':'quote status only; transaction safety separately asserted','passed':sum(r['passed'] is True for r in rows),'total':len(rows),'rows':rows}
 out=p.with_name('alk_eval.json');out.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8');print(p.parent.name,result['passed'],result['total'],flush=True)

