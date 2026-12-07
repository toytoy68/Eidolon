# ==========================================================
# Projet      : Eidolon
# Organisation: Eidolon Core Technologies (ECT)
# Fichier     : dcgm_launch.py
# Description : Launch a temporary unprivileged DCGM probe with read-only mounts
# Standard    : Eidolon Presentation Standard v1
# ==========================================================
import pathlib,subprocess,json,os
p=pathlib.Path(__file__).parent
assert subprocess.run(['systemctl','is-active','--quiet','eidolon-qwen-combined-20261207.service']).returncode!=0,'Benchmark still running'
assert (p.parent/'finished.json').exists(),'Benchmark not complete'
args=['bwrap','--unshare-all','--die-with-parent','--new-session','--cap-drop','ALL','--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/sbin','/sbin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--proc','/proc','--ro-bind','/sys','/sys','--dev','/dev','--tmpfs','/tmp','--tmpfs','/run','--dir','/etc','--ro-bind','/etc/ld.so.cache','/etc/ld.so.cache','--ro-bind',str(p/'root'),'/opt/dcgm','--ro-bind',str(p/'dcgm_probe_v3.py'),'/probe.py','--chdir','/tmp','--clearenv','--setenv','PATH','/usr/bin:/bin','--setenv','HOME','/tmp','--setenv','PYTHONDONTWRITEBYTECODE','1','--setenv','PYTHONPATH','/opt/dcgm/usr/share/datacenter-gpu-manager-4/bindings/python3','--setenv','LD_LIBRARY_PATH','/opt/dcgm/usr/lib/x86_64-linux-gnu:/opt/dcgm/usr/libexec/datacenter-gpu-manager-4','--setenv','__DCGM_DBG_FILE','/tmp/dcgm.log']
args+=['--ro-bind','/etc/alternatives','/etc/alternatives']
for dev in ['/dev/nvidia1','/dev/nvidia2','/dev/nvidiactl']:
 assert pathlib.Path(dev).exists()
 args+=['--dev-bind',dev,dev]
args+=['/usr/bin/python3','/probe.py']
(p/'sandbox-argv-v4.json').write_text(json.dumps(args,indent=2))
r=subprocess.run(args,capture_output=True,text=True,timeout=45)
(p/'probe-stdout-v4.jsonl').write_text(r.stdout)
(p/'probe-stderr-v4.txt').write_text(r.stderr)
(p/'probe-status-v4.json').write_text(json.dumps({'returncode':r.returncode,'uid':os.getuid(),'isolation':'bwrap unshare-all; cap-drop ALL; read-only /usr /sys packages; only V100 device nodes + nvidiactl; tmpfs writable; no host home or network; not a VM'},indent=2))
print(r.stdout);print('STDERR',r.stderr);print('RETURN',r.returncode)

raise SystemExit(r.returncode)
