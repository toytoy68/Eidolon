# ==========================================================
# Projet      : Eidolon
# Organisation: Eidolon Core Technologies (ECT)
# Fichier     : run_extra.py
# Description : Combined benchmark research harness; exact executed source in proof archive
# Standard    : Eidolon Presentation Standard v1
# ==========================================================
import pathlib,time,subprocess,json
p=pathlib.Path(__file__).parent
until=time.monotonic()+600
while subprocess.run(['systemctl','is-active','--quiet','eidolon-qwen-combined-20261207.service']).returncode==0:
 if time.monotonic()>until:raise TimeoutError('Main benchmark still running')
 time.sleep(2)
assert (p/'finished.json').exists()
assert not any('error' in x for x in json.loads((p/'combined-results.json').read_text()))
subprocess.run(['/usr/bin/python3','-u',str(p/'run_control.py')],check=True,cwd=p)
assert (p/'control-finished.json').exists()
subprocess.run(['/usr/bin/python3','-u',str(p/'dcgm/dcgm_launch.py')],check=True,cwd=p)
