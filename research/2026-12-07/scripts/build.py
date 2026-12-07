from pathlib import Path
import subprocess,os,json,time,traceback
old=Path('/srv/eidolon/apps/benchmarks/qwen4-20261207')
b=Path('/srv/eidolon/apps/benchmarks/volta-followup-20261207')
cuda=Path('/srv/eidolon/ssd/work/backlog-20261120/cuda129')
start=time.time()
try:
 subprocess.run(['git','clone','--no-hardlinks',str(old/'llama.cpp'),str(b/'llama.cpp')],check=True)
 sha=subprocess.check_output(['git','-C',str(b/'llama.cpp'),'rev-parse','HEAD'],text=True).strip()
 assert sha=='6606b17dd38199a6320ea788536ab14007ebe60c',sha
 p=b/'llama.cpp/ggml/src/ggml-cuda/fattn-mma-f16.cuh'
 before='GGML_CUDA_FATTN_MMA_CONFIG_CASE(256, 256, 64, 128, 2, 32, 128, 64, 128, 2, false);'
 after=before.replace('32, 128, 64, 128','32, 128, 128, 128')
 t=p.read_text();assert t.count(before)==1;p.write_text(t.replace(before,after))
 (b/'volta.patch').write_text(subprocess.check_output(['git','-C',str(b/'llama.cpp'),'diff'],text=True))
 env=dict(os.environ,PATH=str(cuda/'bin')+':'+os.environ['PATH'],CUDACXX=str(cuda/'bin/nvcc'),LD_LIBRARY_PATH=str(cuda/'lib'))
 cmd=json.loads((old/'inventory/build-command.json').read_text())
 cmd[cmd.index('-S')+1]=str(b/'llama.cpp');cmd[cmd.index('-B')+1]=str(b/'build')
 (b/'build-command.json').write_text(json.dumps(cmd,indent=2))
 subprocess.run(cmd,env=env,check=True,timeout=240)
 subprocess.run(['cmake','--build',str(b/'build'),'--target','llama-server','-j','8'],env=env,check=True,timeout=3600)
 result={'status':'success','source_sha':sha,'seconds':time.time()-start}
except BaseException as e:
 traceback.print_exc();result={'status':'failed','error':str(e),'seconds':time.time()-start}
(b/'build-done.json').write_text(json.dumps(result,indent=2))
