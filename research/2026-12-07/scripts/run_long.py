from harness import *
import hashlib,traceback
results=[]
def records(n):
 rows=[f"R{i:05d}: capteur secteur {i%97}; valeur {(i*37)%997}; état nominal." for i in range(n)]
 for pos,code in [(int(n*.05),'AZURE-7319'),(int(n*.50),'CUIVRE-2648'),(int(n*.95),'OPALE-9052')]:rows[pos]+=' CODE_REPERE='+code
 return 'Réponds uniquement en JSON avec debut, milieu, fin: les trois CODE_REPERE dans leur ordre.\n'+'\n'.join(rows)+'\nDonne les trois codes maintenant.'
expected={'debut':'AZURE-7319','milieu':'CUIVRE-2648','fin':'OPALE-9052'}
for ctx in [16384,65536]:
 for mode,flash,variant in [('off',False,'baseline'),('on',True,'baseline'),('patch',True,'patched')]:
  name='long-'+str(ctx)+'-'+mode
  try:
   with Session(name,ctx=ctx,thinking=False,deadline=1400,flash=flash,variant=variant) as sess:
    lo,hi=4,5000
    while lo+1<hi:
     n=(lo+hi)//2
     if len(sess.api('/tokenize',{'content':records(n)})['tokens'])<=int(ctx*.75):lo=n
     else:hi=n
    p=records(lo);tokens=len(sess.api('/tokenize',{'content':p})['tokens']);runs=[]
    sess.chat('warmup',[{'role':'user','content':'Réponds uniquement OK.'}],max_tokens=16,temperature=0)
    for rep in range(3):
     r=sess.chat('cold-'+str(rep),[{'role':'user','content':p}],max_tokens=100,temperature=0,seed=42,cache_prompt=False,timeout=420)
     try:passed=extract(r['content'])==expected
     except Exception:passed=False
     runs.append(dict(rep=rep,passed=passed,total_s=r['total_s'],usage=r['usage'],content=r['content']))
    results.append(dict(name=name,ctx=ctx,input_tokens=tokens,prompt_sha256=hashlib.sha256(p.encode()).hexdigest(),runs=runs))
  except Exception as e:
   results.append(dict(name=name,error=repr(e),traceback=traceback.format_exc()))
   if s.trip:raise
  finally:save(ROOT/'long-matrix.json',results)
save(ROOT/'long-finished.json',{'complete':True})
print('LONG_MATRIX_COMPLETE',flush=True)
