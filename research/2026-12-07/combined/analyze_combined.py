# ==========================================================
# Projet      : Eidolon
# Organisation: Eidolon Core Technologies (ECT)
# Fichier     : analyze_combined.py
# Description : Summarize fixed combined-profile benchmark evidence
# Standard    : Eidolon Presentation Standard v1
# ==========================================================
import pathlib,json,statistics,hashlib
p=pathlib.Path(__file__).parent
rows=json.loads((p/'combined-results.json').read_text())+json.loads((p/'control-results.json').read_text())
assert len(rows)==7 and not any('error' in r for r in rows)
out={'profiles':[],'limitations':['Sequential fixed order, not randomized; three text repetitions and two vision repetitions per profile.','Memory corpus reused from prior lot: regression check, no longer unseen evaluation.','No long-duration qualification of combined settings or actual CUDA kernel profiling.','Shared UPS meter cannot attribute energy to GPUs or this process.']}
for r in rows:
 s=json.loads((p/'runs'/r['name']/'results/session.json').read_text())
 metrics={}
 for l in (p/'runs'/r['name']/'results/metrics.txt').read_text().splitlines():
  if not l.startswith('#') and 'spec_decode' in l:
   k,v=l.rsplit(' ',1);metrics[k]=float(v)
 d={k:r[k] for k in ['name','flash','mtp','ubatch','split','document_tokens','document_sha256']}
 d['vision']={'passed':sum(v['passed'] for v in r['vision']),'total':len(r['vision']),'median_s':statistics.median(v['seconds'] for v in r['vision'])}
 d['text']={}
 for kind in ['document','numbers']:
  a=[v for v in r['text'] if v['kind']==kind]
  d['text'][kind]={'passed':sum(v['passed'] for v in a),'total':len(a),'median_s':statistics.median(v['seconds'] for v in a),'range_s':[min(v['seconds'] for v in a),max(v['seconds'] for v in a)],'prompt_tokens':[v['usage']['prompt_tokens'] for v in a],'completion_tokens':[v['usage']['completion_tokens'] for v in a],'cached_tokens':[v['usage']['prompt_tokens_details']['cached_tokens'] for v in a]}
 d['memory']={k:r['memory_score'][k] for k in ['total','passed','field_correct','failures']}
 d['memory']['median_s']=statistics.median(v['seconds'] for v in r['memory'])
 d['session']={k:s[k] for k in ['guard_trips','gpu_max_c','hbm_max_c','vram_peak_mib','cpu_max_c','sampled_inference_pss_peak_mib']}
 d['spec_metrics']=metrics
 out['profiles'].append(d)
out['vision_passed']=sum(x['vision']['passed'] for x in out['profiles'])
out['text_passed']=sum(t['passed'] for x in out['profiles'] for t in x['text'].values())
out['memory_passed']=sum(x['memory']['passed'] for x in out['profiles'])
out['requests_evaluated']=sum(len(r['vision'])+len(r['text'])+len(r['memory']) for r in rows)
out['source_sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [p/'run.py',p/'run_control.py',p/'harness.py',p/'support_full.py']}
(p/'combined-summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False,indent=2))
