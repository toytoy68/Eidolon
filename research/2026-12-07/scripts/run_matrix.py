# Eidolon isolated Volta benchmark; original evidence is read only.
from harness import *
import hashlib,traceback
OUT=ROOT/'matrix.json';results=[]
def persist(item):
 results.append(item);save(OUT,results)
def records(n):
 rows=[f"R{i:05d}: capteur secteur {i%97}; valeur {(i*37)%997}; état nominal." for i in range(n)]
 for pos,code in [(int(n*.05),'AZURE-7319'),(int(n*.50),'CUIVRE-2648'),(int(n*.95),'OPALE-9052')]:rows[pos]+=' CODE_REPERE='+code
 return 'Réponds uniquement en JSON avec debut, milieu, fin: les trois CODE_REPERE dans leur ordre.\n'+'\n'.join(rows)+'\nDonne les trois codes maintenant.'
expected={'debut':'AZURE-7319','milieu':'CUIVRE-2648','fin':'OPALE-9052'}
profiles=[
 ('off-baseline',False,'baseline','f16',128),
 ('on-baseline',True,'baseline','f16',128),
 ('on-patched',True,'patched','f16',128),
 ('off-repeat',False,'baseline','f16',128),
 ('on-q8',True,'baseline','q8_0',128),
 ('on-ub512',True,'baseline','f16',512),
 ('on-ub2048',True,'baseline','f16',2048)]
for name,flash,variant,kv,ub in profiles:
 try:
  with Session(name,ctx=8192,thinking=False,deadline=900,flash=flash,variant=variant,kv=kv,ubatch=ub) as sess:
   lo,hi=4,800
   while lo+1<hi:
    n=(lo+hi)//2
    if len(sess.api('/tokenize',{'content':records(n)})['tokens'])<=6100:lo=n
    else:hi=n
   p=records(lo);tokens=len(sess.api('/tokenize',{'content':p})['tokens']);runs=[]
   sess.chat('warmup',[{'role':'user','content':'Réponds uniquement OK.'}],max_tokens=16,temperature=0)
   for rep in range(3):
    for cache in [False,True]:
     r=sess.chat(('warm-' if cache else 'cold-')+str(rep),[{'role':'user','content':p}],max_tokens=100,temperature=0,seed=42,cache_prompt=cache,timeout=240)
     try:passed=extract(r['content'])==expected
     except Exception:passed=False
     runs.append(dict(rep=rep,cache_prompt=cache,passed=passed,total_s=r['total_s'],usage=r['usage'],content=r['content']))
   # Identical explicit prefix, teacher-forced first-token distribution.
   probes=[]
   for ix,prefix in enumerate(['La capitale de la France est','2 + 2 =','La valeur mesurée est']):
    raw=sess.api('/completion',{'prompt':prefix,'n_predict':1,'temperature':0,'seed':42,'cache_prompt':False,'n_probs':10,'return_tokens':True},timeout=60)
    save(sess.dir/'results'/('numeric-'+str(ix)+'.json'),raw);probes.append(raw)
   persist(dict(name=name,flash=flash,variant=variant,kv=kv,ubatch=ub,input_tokens=tokens,prompt_sha256=hashlib.sha256(p.encode()).hexdigest(),runs=runs,numeric_probes=probes))
 except Exception as e:
  persist(dict(name=name,error=repr(e),traceback=traceback.format_exc()))
  if s.trip:raise
print('VOLTA_MATRIX_COMPLETE',flush=True)
