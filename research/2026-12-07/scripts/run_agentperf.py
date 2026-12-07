from harness import *
import subprocess
W=Path('/srv/eidolon/work/veille-followup-20261207')
with Session('agentperf-mini',ctx=8192,thinking=False,flash=True,ubatch=2048,deadline=900) as sess:
 cmd=[str(W/'agentperf-venv/bin/agentperf-local'),'run','--base-url','http://127.0.0.1:18084/v1','--model','qwen4-local','--replay','aa-mini-v1','--output-dir',str(ROOT/'agentperf-mini-result'),'--device','1','--no-power','--no-progress','--tool-mode','none','--tool-choice','none','--output-token-policy','exact','--timeout-seconds','120']
 save(ROOT/'agentperf-command.json',cmd)
 wrapper=['sudo','-n','systemd-run','--unit=eidolon-agentperf-client-20261207','--wait','--pipe','--collect','--uid=toytoy','--property=IPAddressDeny=any','--property=IPAddressAllow=localhost','--property=RuntimeMaxSec=650','--setenv=HF_HUB_OFFLINE=1',*cmd]
 with (ROOT/'agentperf-client.log').open('w') as f:r=subprocess.run(wrapper,stdout=f,stderr=subprocess.STDOUT,timeout=700)
 save(ROOT/'agentperf-exit.json',{'returncode':r.returncode,'scope':'aa-mini-v1 smoke only; not full comparable score; tool execution disabled'})
 sess.check()
