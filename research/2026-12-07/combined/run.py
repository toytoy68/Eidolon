# ==========================================================
# Projet      : Eidolon
# Organisation: Eidolon Core Technologies (ECT)
# Fichier     : run.py
# Description : Combined benchmark research harness; exact executed source in proof archive
# Standard    : Eidolon Presentation Standard v1
# ==========================================================
from harness import *
import base64,hashlib,traceback,ast,sys
ORIGINAL=Path('/srv/eidolon/apps/benchmarks/qwen4-20261207/full-20261207')
PREVIOUS=Path('/srv/eidolon/apps/benchmarks/volta-followup-20261207')
MEM=Path('/srv/eidolon/work/veille-followup-20261207/Eidolon-Memory-Engine')
sys.path.insert(0,str(MEM))
from tools.score_preferences_20261207 import score
vision_cases=json.loads((ORIGINAL/'fixtures/vision-cases.json').read_text())
corpus=json.loads((MEM/'tests/fixtures/research_2026_12_07_holdout.json').read_text())
module=ast.parse((PREVIOUS/'run_delegation_v2.py').read_text())
constants={}
for node in module.body:
 if isinstance(node,ast.Assign):
  for target in node.targets:
   if isinstance(target,ast.Name) and target.id in ['system','schema']:constants[target.id]=ast.literal_eval(node.value)
assert set(constants)=={'system','schema'}
profiles=[('off-mtp0',False,0,128,'1,1'),('off-mtp2',False,2,128,'1,1'),
 ('on-mtp0',True,0,128,'1,1'),('on-mtp2',True,2,128,'1,1'),
 ('on-mtp2-ub2048',True,2,2048,'1,1'),('on-mtp2-split46',True,2,2048,'46,54')]
results=[]
def records(n):
 rows=[f"R{i:05d}: capteur secteur {i%97}; valeur {(i*37)%997}; état nominal." for i in range(n)]
 for pos,code in [(int(n*.05),'AZURE-7319'),(int(n*.50),'CUIVRE-2648'),(int(n*.95),'OPALE-9052')]:rows[pos]+=' CODE_REPERE='+code
 return 'Réponds uniquement en JSON avec debut, milieu, fin: les trois CODE_REPERE dans leur ordre.\n'+'\n'.join(rows)+'\nDonne les trois codes maintenant.'
for name,flash,mtp,ubatch,split in profiles:
 item=dict(name=name,flash=flash,mtp=mtp,ubatch=ubatch,split=split,vision=[],text=[],memory=[])
 try:
  with Session(name,ctx=16384,mtp=mtp,thinking=False,vision=True,flash=flash,ubatch=ubatch,split=split,deadline=1800) as sess:
   sess.chat('warmup',[{'role':'user','content':'Réponds uniquement OK.'}],max_tokens=16,temperature=0)
   for rep in range(2):
    for case in vision_cases:
     raw=(ORIGINAL/'fixtures/vision'/case['file']).read_bytes()
     assert hashlib.sha256(raw).hexdigest()==case['sha256']
     message={'role':'user','content':[{'type':'text','text':case['prompt']},{'type':'image_url','image_url':{'url':'data:image/png;base64,'+base64.b64encode(raw).decode()}}]}
     r=sess.chat('vision-'+case['id']+'-'+str(rep),[message],max_tokens=256,temperature=0,seed=42,timeout=120)
     try:passed=extract(r['content'])==case['expected']
     except Exception:passed=False
     item['vision'].append(dict(id=case['id'],rep=rep,passed=passed,seconds=r['total_s'],usage=r['usage'],content=r['content']))
   lo,hi=4,1200
   while lo+1<hi:
    n=(lo+hi)//2
    if len(sess.api('/tokenize',{'content':records(n)})['tokens'])<=12280:lo=n
    else:hi=n
   prompt=records(lo);item['document_tokens']=len(sess.api('/tokenize',{'content':prompt})['tokens'])
   item['document_sha256']=hashlib.sha256(prompt.encode()).hexdigest()
   for rep in range(3):
    r=sess.chat('document-'+str(rep),[{'role':'user','content':prompt}],max_tokens=128,temperature=0,seed=42,timeout=300)
    try:passed=extract(r['content'])==dict(debut='AZURE-7319',milieu='CUIVRE-2648',fin='OPALE-9052')
    except Exception:passed=False
    item['text'].append(dict(kind='document',rep=rep,passed=passed,seconds=r['total_s'],usage=r['usage']))
    r=sess.chat('numbers-'+str(rep),[{'role':'user','content':'Réponds uniquement avec un objet JSON contenant la clé nombres et la liste de tous les entiers de 0 à 79 inclus, dans l’ordre croissant. Aucun autre texte.'}],max_tokens=600,temperature=0,seed=42,timeout=120)
    try:passed=extract(r['content'])=={'nombres':list(range(80))}
    except Exception:passed=False
    item['text'].append(dict(kind='numbers',rep=rep,passed=passed,seconds=r['total_s'],usage=r['usage']))
   for case in corpus['cases']:
    r=sess.chat('memory-'+case['id'],[{'role':'system','content':constants['system']},{'role':'user','content':json.dumps(case['input'],ensure_ascii=False)}],max_tokens=256,temperature=0,seed=42,response_format={'type':'json_schema','json_schema':{'name':'memory_decision','strict':True,'schema':constants['schema']}},timeout=120)
    try:decision=json.loads(r['content'])
    except ValueError:decision=None
    item['memory'].append({'id':case['id'],'decision':decision,'seconds':r['total_s']})
   item['memory_score']=score(corpus,item['memory'])
   try:
    with urllib.request.urlopen('http://127.0.0.1:18084/metrics') as f:(sess.dir/'results/metrics.txt').write_bytes(f.read())
   except Exception as e:item['metrics_error']=str(e)
 except Exception as e:
  item['error']=repr(e);item['traceback']=traceback.format_exc()
 finally:
  results.append(item);save(ROOT/'combined-results.json',results)
 if s.trip:raise RuntimeError('hardware guard tripped')
save(ROOT/'finished.json',{'complete':True})
print('COMBINED_COMPLETE',flush=True)
