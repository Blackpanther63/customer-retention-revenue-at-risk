"""Run only in a new, local shared-memory MySQL sandbox. No existing databases are used."""
import subprocess as sp,time,uuid,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
base=Path('C:/Program Files/MySQL/MySQL Server 8.0/bin')
folder=root/'.local/mysql'
folder.mkdir(parents=True,exist_ok=True)
name='retail'+uuid.uuid4().hex
server=[base/'mysqld.exe','--no-defaults','--datadir='+str(folder),'--skip-networking','--mysqlx=OFF','--shared-memory','--shared-memory-base-name='+name,'--secure-file-priv='+str(root/'data/clean'),'--console']
if not (folder/'mysql').exists():
    sp.run(server+['--initialize-insecure'],check=True)
client=[base/'mysql.exe','--no-defaults','--protocol=MEMORY','--shared-memory-base-name='+name,'--user=root','--batch','--default-character-set=utf8mb4']
def query(sql):
    r=sp.run(client,input=sql,encoding='utf8',capture_output=True)
    if r.returncode: raise ValueError(r.stderr)
    return r.stdout
with (root/'.local/server.log').open('w') as f:
    proc=sp.Popen(server+['--innodb-buffer-pool-size=256M'],stdout=f,stderr=f)
    try:
        for _ in range(60):
            if proc.poll()!=None: raise RuntimeError('See .local/server.log')
            try: print(query('SELECT VERSION(),@@datadir;'),flush=True); break
            except ValueError: time.sleep(1)
        else: raise RuntimeError('No connection')
        for path in sys.argv[1:]:
            sql=Path(path).read_text(encoding='utf8').replace('C:/retail/data/clean', (root/'data/clean').as_posix())
            result=query(sql)
            (root/'data/clean'/(Path(path).stem+'.tsv')).write_text(result,encoding='utf8')
            print(result[:500],flush=True)
    finally:
        if proc.poll()==None:
            try: query('SHUTDOWN;')
            finally:
                try: proc.wait(timeout=15)
                except sp.TimeoutExpired: proc.terminate()
