from pathlib import Path
import json,statistics,math,hashlib,subprocess
b=Path(__file__).parent
def read(n):return json.loads((b/n).read_text())
result={'schema':'eidolon/volta-followup/1','profiles':[],'long_profiles':[],'delegation':{},'guard_trips':[]}
for fn,key in [('matrix.json','profiles'),('long-matrix.json','long_profiles')]:
 if not (b/fn).exists():continue
 for r in read(fn):
  x={k:v for k,v in r.items() if k not in ['runs','numeric_probes','traceback']}
  if 'runs' in r:
   runs=r['runs'];cold=[z for z in runs if not z.get('cache_prompt',False)];warm=[z for z in runs if z.get('cache_prompt')]
   x.update(passed=sum(z['passed'] for z in runs),total=len(runs),cold_median_s=statistics.median(z['total_s'] for z in cold),
      cold_cached_tokens=[z['usage'].get('prompt_tokens_details',{}).get('cached_tokens') for z in cold])
   if warm:x.update(warm_median_s=statistics.median(z['total_s'] for z in warm),warm_cached_tokens=[z['usage'].get('prompt_tokens_details',{}).get('cached_tokens') for z in warm])
  result[key].append(x)
a=read('matrix.json');base=a[0].get('numeric_probes',[])
result['numeric_probes']=[]
for r in a[1:]:
 if 'numeric_probes' not in r:continue
 diffs=[];same=[]
 for x,y in zip(base,r['numeric_probes']):
  same.append(x.get('tokens')==y.get('tokens'))
  xp={z['id']:z['logprob'] for z in x['completion_probabilities'][0]['top_logprobs']}
  yp={z['id']:z['logprob'] for z in y['completion_probabilities'][0]['top_logprobs']}
  diffs.extend(abs(math.exp(xp[k])-math.exp(yp[k])) for k in xp.keys()&yp.keys())
 result['numeric_probes'].append(dict(name=r['name'],same_top1=same,max_abs_probability_diff=max(diffs,default=None),scope='3 short prefixes, shared top-10 IDs only; not full numeric equivalence'))
for name in ['delegation-qwen','delegation-gemma3','delegation-v2-qwen','delegation-v2-gemma3']:
 p=b/(name+'-score.json')
 if p.exists():
  d=read(p.name);result['delegation'][name]={k:v for k,v in d.items() if k not in ['observations','failures']}
  result['delegation'][name]['median_s']=statistics.median(z['seconds'] for z in d['observations'])
sessions=[]
for p in (b/'runs').glob('*/results/session.json'):
 d=json.loads(p.read_text());sessions.append(d)
 if d.get('guard_trips'):result['guard_trips'].append({'session':p.parent.parent.parent.name,'trips':d['guard_trips']})
result['session_count']=len(sessions)
for k in ['gpu_max_c','hbm_max_c','vram_peak_mib']:
 result[k]=[max((d[k][i] for d in sessions if k in d),default=None) for i in [0,1]]
result['cpu_max_c']=max((d['cpu_max_c'] for d in sessions if 'cpu_max_c'in d),default=None)
result['agentperf_attempts']=[read(n) for n in ['agentperf-exit.json','agentperf-v2-exit.json'] if (b/n).exists()]
result['agentperf_summary']=read('agentperf-mini-v2-result/summary.json') if (b/'agentperf-mini-v2-result/summary.json').exists() else None
result['source_sha']=read('build-done.json').get('source_sha')
result['patch_sha256']=hashlib.sha256((b/'volta.patch').read_bytes()).hexdigest()
result['shared_meter_scope']='upstream UPS/shared installation, no per-model energy attribution claimed'
(b/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False,indent=2))
